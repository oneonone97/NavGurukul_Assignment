"""
Content analyzer for classifying and extracting meaningful information from presentations
"""

import cv2
import numpy as np
from typing import Dict, List, Optional, Tuple
import re
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ContentType(Enum):
    CODE = "code"
    SLIDES = "slides"
    DIAGRAM = "diagram"
    UI_INTERFACE = "ui_interface"
    TEXT_DOCUMENT = "text_document"
    UNKNOWN = "unknown"


@dataclass
class ContentAnalysis:
    """Result of content analysis"""
    content_type: ContentType
    confidence: float
    extracted_text: str
    key_elements: List[str]
    metadata: Dict
    description: str


class ContentAnalyzer:
    """Analyzes captured content to determine type and extract meaningful information"""

    def __init__(self):
        # Code detection patterns
        self.code_patterns = [
            r'^\s*(def|class|import|from|if|for|while|try|except)\s+',  # Python
            r'^\s*(function|var|let|const|class)\s+',  # JavaScript
            r'^\s*(public|private|class|void|int|String)\s+',  # Java/C#
            r'^\s*(#include|<iostream>|int main)',  # C/C++
            r'^\s*(package|import|public class)',  # Java
            r'{\s*$',  # Opening braces (common in many languages)
            r'}\s*$',  # Closing braces
            r';\s*$',  # Semicolons (C-style languages)
        ]

        # Slide detection patterns
        self.slide_patterns = [
            r'(?i)(title|slide|page)\s*\d+',  # Slide numbers
            r'(?i)(bullet|•|\*\s)',  # Bullet points
            r'(?i)(chapter|section|topic)',  # Section headers
            r'\d+\.\s+[A-Z]',  # Numbered lists
        ]

        # UI detection patterns
        self.ui_patterns = [
            r'(?i)(button|click|menu|toolbar)',  # UI elements
            r'(?i)(login|signup|submit|cancel)',  # Form elements
            r'(?i)(dashboard|interface|panel)',  # UI descriptions
        ]

    def analyze_image(self, image: np.ndarray, ocr_text: str = "") -> ContentAnalysis:
        """Analyze image and OCR text to classify content type"""

        # Get image features
        features = self._extract_image_features(image)

        # Analyze text content
        text_analysis = self._analyze_text_content(ocr_text)

        # Determine content type based on multiple factors
        content_type, confidence = self._classify_content(features, text_analysis)

        # Extract key elements
        key_elements = self._extract_key_elements(content_type, ocr_text, features)

        # Generate description
        description = self._generate_description(content_type, key_elements)

        return ContentAnalysis(
            content_type=content_type,
            confidence=confidence,
            extracted_text=ocr_text,
            key_elements=key_elements,
            metadata={
                "image_features": features,
                "text_analysis": text_analysis
            },
            description=description
        )

    def _extract_image_features(self, image: np.ndarray) -> Dict:
        """Extract visual features from image"""
        features = {}

        # Basic image properties
        height, width = image.shape[:2]
        features["dimensions"] = (width, height)
        features["aspect_ratio"] = width / height if height > 0 else 0

        # Color analysis
        if len(image.shape) == 3:
            # Convert to HSV for better color analysis
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            features["color_variance"] = np.var(hsv)
            features["brightness"] = np.mean(hsv[:, :, 2])
        else:
            features["color_variance"] = 0
            features["brightness"] = np.mean(image)

        # Edge detection (useful for diagrams and UI elements)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        edges = cv2.Canny(gray, 50, 150)
        features["edge_density"] = np.sum(edges > 0) / (height * width)

        # Text-like regions (high contrast areas)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        features["text_density"] = np.sum(thresh == 0) / (height * width)

        return features

    def _analyze_text_content(self, text: str) -> Dict:
        """Analyze text content for patterns"""
        analysis = {
            "total_length": len(text),
            "line_count": len(text.split('\n')),
            "word_count": len(text.split()),
            "code_indicators": 0,
            "slide_indicators": 0,
            "ui_indicators": 0,
            "avg_line_length": 0,
            "has_code_syntax": False
        }

        if analysis["line_count"] > 0:
            analysis["avg_line_length"] = analysis["total_length"] / analysis["line_count"]

        lines = text.split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check for code patterns
            for pattern in self.code_patterns:
                if re.search(pattern, line, re.MULTILINE):
                    analysis["code_indicators"] += 1
                    analysis["has_code_syntax"] = True
                    break

            # Check for slide patterns
            for pattern in self.slide_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    analysis["slide_indicators"] += 1
                    break

            # Check for UI patterns
            for pattern in self.ui_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    analysis["ui_indicators"] += 1
                    break

        return analysis

    def _classify_content(self, features: Dict, text_analysis: Dict) -> Tuple[ContentType, float]:
        """Classify content based on features and text analysis"""

        scores = {
            ContentType.CODE: 0,
            ContentType.SLIDES: 0,
            ContentType.DIAGRAM: 0,
            ContentType.UI_INTERFACE: 0,
            ContentType.TEXT_DOCUMENT: 0
        }

        # Code classification
        if text_analysis["code_indicators"] > text_analysis["line_count"] * 0.1:
            scores[ContentType.CODE] += 30
        if text_analysis["has_code_syntax"]:
            scores[ContentType.CODE] += 40
        if text_analysis["avg_line_length"] < 80:  # Code tends to have shorter lines
            scores[ContentType.CODE] += 20

        # Slides classification
        if text_analysis["slide_indicators"] > 0:
            scores[ContentType.SLIDES] += 40
        if features["aspect_ratio"] > 1.3:  # Wide aspect ratio common in slides
            scores[ContentType.SLIDES] += 20
        if text_analysis["line_count"] < 20:  # Slides have fewer lines
            scores[ContentType.SLIDES] += 20

        # Diagram classification
        if features["edge_density"] > 0.05:  # High edge density indicates diagrams
            scores[ContentType.DIAGRAM] += 40
        if features["color_variance"] < 1000:  # Diagrams often have simpler colors
            scores[ContentType.DIAGRAM] += 20

        # UI Interface classification
        if text_analysis["ui_indicators"] > 0:
            scores[ContentType.UI_INTERFACE] += 30
        if features["brightness"] > 150:  # UI often has bright backgrounds
            scores[ContentType.UI_INTERFACE] += 20

        # Text document classification (fallback)
        if text_analysis["word_count"] > 100:
            scores[ContentType.TEXT_DOCUMENT] += 30

        # Find the highest scoring content type
        best_type = max(scores.keys(), key=lambda x: scores[x])
        confidence = scores[best_type] / 100.0

        # If confidence is too low, classify as unknown
        if confidence < 0.3:
            return ContentType.UNKNOWN, confidence

        return best_type, min(confidence, 1.0)

    def _extract_key_elements(self, content_type: ContentType, text: str, features: Dict) -> List[str]:
        """Extract key elements based on content type"""
        elements = []

        if content_type == ContentType.CODE:
            # Extract function names, classes, imports
            functions = re.findall(r'def\s+(\w+)', text)
            classes = re.findall(r'class\s+(\w+)', text)
            imports = re.findall(r'(?:import|from)\s+([^\n]+)', text)

            elements.extend([f"Function: {f}" for f in functions[:5]])
            elements.extend([f"Class: {c}" for c in classes[:3]])
            elements.extend([f"Import: {i.strip()}" for i in imports[:5]])

        elif content_type == ContentType.SLIDES:
            # Extract titles and bullet points
            lines = text.split('\n')
            for line in lines[:10]:
                line = line.strip()
                if line and len(line) < 100:  # Reasonable title length
                    if not line.startswith(('•', '-', '*')):  # Not a bullet point
                        elements.append(f"Title/Header: {line}")
                    else:
                        elements.append(f"Bullet: {line}")

        elif content_type == ContentType.UI_INTERFACE:
            # Extract UI elements and actions
            ui_elements = re.findall(r'(?i)(button|menu|input|form|panel|toolbar)', text)
            actions = re.findall(r'(?i)(click|submit|login|signup|cancel)', text)

            elements.extend([f"UI Element: {elem}" for elem in set(ui_elements)])
            elements.extend([f"Action: {action}" for action in set(actions)])

        # Always include some raw text snippets
        words = text.split()
        if len(words) > 10:
            snippet = ' '.join(words[:20]) + "..."
            elements.append(f"Text snippet: {snippet}")

        return elements[:10]  # Limit to 10 key elements

    def _generate_description(self, content_type: ContentType, key_elements: List[str]) -> str:
        """Generate a human-readable description of the content"""
        descriptions = {
            ContentType.CODE: "Source code implementation showing programming concepts",
            ContentType.SLIDES: "Presentation slides with structured information",
            ContentType.DIAGRAM: "Visual diagram or flowchart illustrating concepts",
            ContentType.UI_INTERFACE: "User interface showing application design",
            ContentType.TEXT_DOCUMENT: "Text document with detailed information",
            ContentType.UNKNOWN: "Unrecognized content type"
        }

        base_desc = descriptions.get(content_type, "Unknown content")

        if key_elements:
            base_desc += f" featuring: {', '.join(key_elements[:3])}"

        return base_desc
