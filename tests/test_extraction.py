#!/usr/bin/env python3
"""
Unit tests for insurance policy OCR extraction system.
"""

import pytest
import os
import tempfile
import json
from pathlib import Path
from unittest.mock import patch, MagicMock

# Import modules to test
from ocr_module import OCRExtractor, extract_text_from_pdf
from parser import InsuranceParser, parse_insurance_text


class TestOCRExtractor:
    """Test cases for OCR extraction functionality."""

    @pytest.fixture
    def extractor(self):
        """Create OCR extractor instance."""
        return OCRExtractor(use_gpu=False)

    def test_initialization(self, extractor):
        """Test OCR extractor initialization."""
        assert extractor.lang == 'en'
        assert extractor.use_gpu == False
        assert hasattr(extractor, 'ocr')

    @patch('ocr_module.convert_from_path')
    def test_convert_pdf_to_images(self, mock_convert, extractor):
        """Test PDF to images conversion."""
        # Mock PIL images
        mock_images = [MagicMock() for _ in range(2)]
        for img in mock_images:
            img.__class__ = type('MockImage', (), {'__array__': lambda self: MagicMock()})()
        mock_convert.return_value = mock_images

        with patch('ocr_module.cv2.cvtColor') as mock_cvt:
            mock_cvt.return_value = MagicMock()  # Mock numpy array
            images = extractor.convert_pdf_to_images('test.pdf')

            assert len(images) == 2
            mock_convert.assert_called_once_with('test.pdf', dpi=300)

    def test_extract_text_from_image_low_confidence(self, extractor):
        """Test text extraction with low confidence filtering."""
        # Mock OCR results with low confidence
        mock_results = [[[
            [[0, 0], [100, 0], [100, 50], [0, 50]],  # bbox
            ('test text', 0.3)  # text, confidence
        ]]]

        with patch.object(extractor.ocr, 'ocr', return_value=mock_results):
            mock_image = MagicMock()
            text = extractor.extract_text_from_image(mock_image)

            # Should be empty due to low confidence
            assert text == ""

    def test_extract_text_from_image_high_confidence(self, extractor):
        """Test text extraction with high confidence."""
        # Mock OCR results with high confidence
        mock_results = [[[
            [[0, 0], [100, 0], [100, 50], [0, 50]],  # bbox
            ('POLICY NUMBER', 0.9)  # text, confidence
        ]]]

        with patch.object(extractor.ocr, 'ocr', return_value=mock_results):
            mock_image = MagicMock()
            text = extractor.extract_text_from_image(mock_image)

            assert 'POLICY NUMBER' in text

    @patch('ocr_module.Path')
    @patch('ocr_module.extract_text_from_pdf')
    def test_extract_text_from_pdf_file_not_found(self, mock_extract, mock_path):
        """Test PDF extraction with non-existent file."""
        mock_path.return_value.exists.return_value = False

        with pytest.raises(FileNotFoundError):
            extract_text_from_pdf('nonexistent.pdf')


class TestInsuranceParser:
    """Test cases for insurance document parsing."""

    @pytest.fixture
    def parser(self):
        """Create parser instance."""
        return InsuranceParser()

    def test_initialization(self, parser):
        """Test parser initialization."""
        assert hasattr(parser, 'patterns')
        assert 'insurance_company' in parser.patterns
        assert 'policy_no' in parser.patterns

    def test_clean_text(self, parser):
        """Test text cleaning functionality."""
        dirty_text = "  Test   Text  \n  With    Spaces  "
        clean = parser.clean_text(dirty_text)
        assert clean == "Test Text With Spaces"

    def test_extract_field_success(self, parser):
        """Test successful field extraction."""
        text = "Policy Number: D123456789"
        pattern = parser.patterns['policy_no']
        result = parser.extract_field(text, pattern)
        assert result == "D123456789"

    def test_extract_field_not_found(self, parser):
        """Test field extraction when pattern not found."""
        text = "Some random text"
        pattern = parser.patterns['policy_no']
        result = parser.extract_field(text, pattern)
        assert result == "--"

    def test_extract_period_of_policy(self, parser):
        """Test period of policy extraction."""
        text = "From: 14-Dec-2025 00:00:01 To: 13-Dec-2026 23:59:59"
        period = parser.extract_period_of_policy(text)

        assert 'own_damage_cover_and_optional_covers' in period
        assert period['own_damage_cover_and_optional_covers']['from'] == "14-Dec-2025 00:00:01"
        assert period['own_damage_cover_and_optional_covers']['to'] == "13-Dec-2026 23:59:59"

    def test_extract_vehicle_idv_empty(self, parser):
        """Test vehicle IDV extraction with no matches."""
        text = "Some random text without IDV data"
        idv_data = parser.extract_vehicle_idv(text)

        # Should return default structure
        assert len(idv_data) == 5  # Default 5 years
        assert idv_data[0]['year'] == "Year 1"
        assert idv_data[0]['vehicle_idv'] == "--"

    def test_extract_premium_details(self, parser):
        """Test premium details extraction."""
        text = "Own Damage Premium: 288.29 NCB: 288.29 Basic Third Party: 576.58 Total OD: 288.29 Net Premium: 1654.29 CGST: 148.89 SGST: 148.89 Final Premium: 1952.07"
        premium = parser.extract_premium_details(text)

        assert premium['own_damage_premium_a']['own_damage_premium'] == "288.29"
        assert premium['own_damage_premium_a']['ncb_50_percent'] == "288.29"
        assert premium['final_premium'] == "1952.07"

    def test_extract_legal_rules_default(self, parser):
        """Test legal rules extraction with default fallback."""
        text = "Some random text"
        rules = parser.extract_legal_rules(text)

        # Should return default rules
        assert len(rules) == 4
        assert "Geographical Area" in rules[0]

    def test_parse_complete_document(self, parser):
        """Test complete document parsing."""
        # Sample insurance document text
        sample_text = """
        Insurance Company: Go Digit General Insurance Ltd.
        Insurance Type: Digit Two-Wheeler Insurance
        UIN: IRDA/N158RP/MT0045V01202425
        Insured Name: KEDAR PRASAD SWARNKAR
        Address: P.NO.1 SHRI NATH NAGAR SHYOPUR, SANGANER, JAIPUR
        Mobile: xxxxxxxxx7913
        Email: test@example.com
        Policy No: D226886697 / 04122025
        Issue Date: 04-Dec-2025
        Invoice No: IA204268263
        Registration No: RJ14HP6790
        RTO: Jaipur, RAJASTHAN
        Make: ROYAL ENFIELD
        Model: CLASSIC/350 REDDITCH
        Engine No: U3S5C1GM384448
        Chassis No: ME3U3S5C1GM738872
        """

        result = parser.parse(sample_text)

        # Test key extractions
        assert result['insurance_company'] == "Go Digit General Insurance Ltd."
        assert result['insured_person']['name'] == "KEDAR PRASAD SWARNKAR"
        assert result['vehicle_details']['vehicle_registration_no'] == "RJ14HP6790"
        assert result['vehicle_details']['make'] == "ROYAL ENFIELD"


class TestIntegration:
    """Integration tests for the complete pipeline."""

    @patch('ocr_module.extract_text_from_pdf')
    def test_parse_insurance_text_function(self, mock_extract):
        """Test the main parse function."""
        mock_extract.return_value = "Policy No: TEST123 Insurance Company: Test Corp"

        # This would normally extract text, but we'll mock it
        # For unit testing, we can directly test the parser
        text = "Policy No: TEST123 Insurance Company: Test Corp"
        result = parse_insurance_text(text)

        assert isinstance(result, dict)
        assert 'insurance_company' in result
        assert 'policy_details' in result


if __name__ == '__main__':
    pytest.main([__file__])
