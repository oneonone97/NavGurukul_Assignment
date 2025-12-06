#!/usr/bin/env python3
"""
Demo script for AI Interviewer
Shows how to use the system with mock data
"""

import asyncio
import logging
from src.interview.interviewer import Interviewer
from src.interview.session import InterviewSession

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_ocr():
    """Test the DeepSeek-OCR functionality"""
    try:
        from src.vision.ocr_engine import OCREngine
        import numpy as np

        print("🔍 Testing DeepSeek-OCR...")

        # Create OCR engine
        ocr_engine = OCREngine()

        # Initialize
        await ocr_engine.initialize()
        print("✅ DeepSeek-OCR initialized")

        # Create a simple test image (white image with black text would be ideal, but for demo we'll use a blank image)
        # In a real scenario, you'd load an actual image with text
        test_image = np.ones((100, 300, 3), dtype=np.uint8) * 255  # White image

        # Test OCR (this might not extract meaningful text from a blank image, but tests the pipeline)
        result = await ocr_engine.extract_text_async(test_image)
        print(f"📝 OCR Result: '{result['text']}' (Confidence: {result['confidence']}%)")
        print("✅ DeepSeek-OCR test completed")

    except ImportError as e:
        print(f"⚠️  OCR test skipped: Missing dependencies - {e}")
        print("   Install required packages: pip install transformers torch opencv-python")
    except Exception as e:
        print(f"❌ OCR test failed: {e}")
        import traceback
        traceback.print_exc()


async def test_speech():
    """Test speech transcription functionality"""
    try:
        from src.speech.speech_transcription import SpeechTranscription

        print("🎤 Testing Speech Transcription...")

        transcription = SpeechTranscription()
        await transcription.initialize()

        # Test getting supported languages
        languages = await transcription.get_supported_languages()
        print(f"✅ Supported languages: {len(languages)} languages")
        print("✅ Speech transcription initialized")

    except ImportError as e:
        print(f"⚠️  Speech test skipped: OpenAI Whisper not installed - {e}")
        print("   Install with: pip install openai-whisper")
    except Exception as e:
        print(f"❌ Speech test failed: {e}")


async def demo_interview():
    """Demonstrate the interview system with mock data"""

    print("🤖 AI Interviewer Demo")
    print("=" * 50)

    # Initialize interviewer
    interviewer = Interviewer()

    try:
        print("🔧 Initializing components...")
        await interviewer.initialize()

        # Create a demo session
        session = interviewer.create_session(
            student_name="Demo Student",
            project_title="Sample ML Project"
        )

        print(f"📝 Created session: {session.session_id}")
        print(f"👤 Student: {session.student_name}")
        print(f"📊 Project: {session.project_title}")

        # Simulate presentation content
        print("\n📊 Simulating content analysis...")

        # Mock content analysis results
        mock_content = [
            {
                "content_type": "code",
                "text_content": "def train_model(X, y):\n    model = RandomForestClassifier()\n    model.fit(X, y)\n    return model",
                "key_elements": ["RandomForestClassifier", "train_model", "fit"],
                "confidence": 0.95
            },
            {
                "content_type": "slides",
                "text_content": "Machine Learning Pipeline\n1. Data Collection\n2. Preprocessing\n3. Model Training\n4. Evaluation",
                "key_elements": ["Machine Learning", "Pipeline", "Training"],
                "confidence": 0.88
            }
        ]

        for i, content in enumerate(mock_content):
            from src.interview.session import PresentationContent
            from datetime import datetime

            content_obj = PresentationContent(
                timestamp=datetime.now(),
                content_type=content["content_type"],
                text_content=content["text_content"],
                key_elements=content["key_elements"],
                confidence=content["confidence"],
                description=f"Detected {content['content_type']} content"
            )

            session.add_presentation_content(content_obj)
            print(f"✅ Added content {i+1}: {content['content_type']} ({content['confidence']*100:.1f}% confidence)")

        # Generate questions
        print("\n🤖 Generating AI questions...")

        if interviewer.question_generator:
            context_info = {
                "key_elements": ["RandomForestClassifier", "Machine Learning", "Pipeline"],
                "project_type": "machine_learning",
                "previous_responses": []
            }

            questions = await interviewer.question_generator.generate_questions(
                content_text="Machine learning model training with RandomForest",
                content_type="code",
                context_info=context_info,
                num_questions=3
            )

            for i, question in enumerate(questions):
                print(f"❓ Question {i+1}: {question.question}")
                print(f"   Type: {question.question_type.value}")
                print(f"   Expected keywords: {', '.join(question.expected_keywords)}")
                print()

                # Add question to session
                from src.interview.session import InterviewQuestion
                from datetime import datetime
                import uuid

                q_obj = InterviewQuestion(
                    id=str(uuid.uuid4()),
                    question_text=question.question,
                    question_type=question.question_type.value,
                    asked_at=datetime.now()
                )
                session.add_question(q_obj)

        # Simulate responses and evaluation
        print("📝 Simulating student responses and evaluation...")

        mock_responses = [
            "I used RandomForestClassifier because it handles non-linear relationships well and provides feature importance scores. The model was trained on 80% of the data and validated on 20%.",
            "For preprocessing, I handled missing values with median imputation, scaled numerical features, and used one-hot encoding for categorical variables.",
            "The model's accuracy was 85% on the test set. I addressed overfitting by tuning hyperparameters and using cross-validation."
        ]

        for i, response in enumerate(mock_responses):
            if i < len(session.questions):
                # Update question with response
                session.update_question_response(session.questions[i].id, response)

                # Evaluate response
                if interviewer.question_generator:
                    evaluation = await interviewer.question_generator.evaluate_response(
                        session.questions[i],
                        response
                    )
                    session.update_question_evaluation(session.questions[i].id, evaluation)

                    print(f"✅ Response {i+1} evaluated: Score {evaluation.get('score', 'N/A')}/10")

        # Generate final report
        print("\n📊 Generating final evaluation report...")
        report = session.generate_feedback_report()

        print(f"🏆 Overall Score: {report['scores']['overall']}/10")
        print(f"📈 Grade: {report['scores']['grade']}")
        print(f"⏱️  Duration: {report['duration'] // 60} minutes")
        print(f"❓ Questions Asked: {report['total_questions']}")

        print("\n📋 Detailed Scores:")
        for criterion, score in report['scores'].items():
            if criterion != 'overall':
                print(f"   {criterion.replace('_', ' ').title()}: {score}/10")

        print("\n💪 Strengths:")
        for strength in report['strengths'][:3]:
            print(f"   ✅ {strength}")

        if report['areas_for_improvement']:
            print("\n🔧 Areas for Improvement:")
            for area in report['areas_for_improvement'][:3]:
                print(f"   📈 {area}")

        # Complete session
        session.complete_session()
        print(f"\n✅ Demo completed successfully!")

    except Exception as e:
        logger.error(f"Demo error: {e}")
        print(f"❌ Demo failed: {e}")

    finally:
        await interviewer.cleanup()


def main():
    """Run the demo"""
    print("🤖 AI Interviewer Demo with DeepSeek-OCR")
    print("=" * 50)
    print("This demo shows the system's capabilities with mock data.\n")

    # Test components
    asyncio.run(test_ocr())
    print()
    asyncio.run(test_speech())
    print()

    # Run main demo
    asyncio.run(demo_interview())


if __name__ == "__main__":
    main()
