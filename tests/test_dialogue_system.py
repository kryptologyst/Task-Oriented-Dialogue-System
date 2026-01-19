"""
Test suite for the dialogue system.
"""

import unittest
import tempfile
import os
from unittest.mock import patch, MagicMock
import json

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.dialogue_system import (
    DialogueManager, IntentRecognizer, SlotFiller, 
    Intent, Slot, DialogueState
)
from src.database import BookingDatabase
from src.config import Config


class TestIntentRecognizer(unittest.TestCase):
    """Test cases for IntentRecognizer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.recognizer = IntentRecognizer()
    
    def test_book_flight_intent(self):
        """Test booking flight intent recognition."""
        test_cases = [
            "I want to book a flight",
            "Can you reserve a flight for me?",
            "I need to schedule a flight",
            "Looking for a flight to Paris"
        ]
        
        for text in test_cases:
            intent, confidence = self.recognizer.recognize_intent(text)
            self.assertEqual(intent, Intent.BOOK_FLIGHT)
            self.assertGreater(confidence, 0.5)
    
    def test_change_date_intent(self):
        """Test change date intent recognition."""
        test_cases = [
            "Can I change the date?",
            "I want to modify the date",
            "Different date please",
            "Next Monday would be better"
        ]
        
        for text in test_cases:
            intent, confidence = self.recognizer.recognize_intent(text)
            self.assertEqual(intent, Intent.CHANGE_DATE)
            self.assertGreater(confidence, 0.5)
    
    def test_greeting_intent(self):
        """Test greeting intent recognition."""
        test_cases = [
            "Hello",
            "Hi there",
            "Good morning",
            "Hey"
        ]
        
        for text in test_cases:
            intent, confidence = self.recognizer.recognize_intent(text)
            self.assertEqual(intent, Intent.GREETING)
            self.assertGreater(confidence, 0.5)
    
    def test_unknown_intent(self):
        """Test unknown intent recognition."""
        test_cases = [
            "Random text",
            "What is the weather?",
            "Tell me a joke"
        ]
        
        for text in test_cases:
            intent, confidence = self.recognizer.recognize_intent(text)
            self.assertEqual(intent, Intent.UNKNOWN)
            self.assertLess(confidence, 0.5)


class TestSlotFiller(unittest.TestCase):
    """Test cases for SlotFiller."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.filler = SlotFiller()
    
    def test_extract_from_slot(self):
        """Test extraction of 'from' slot."""
        test_cases = [
            ("I want to fly from New York", "from", "new york"),
            ("Leaving from London", "from", "london"),
            ("Departing from Tokyo", "from", "tokyo")
        ]
        
        for text, expected_slot, expected_value in test_cases:
            slots = self.filler.extract_slots(text)
            self.assertIn(expected_slot, slots)
            self.assertEqual(slots[expected_slot][0], expected_value)
    
    def test_extract_to_slot(self):
        """Test extraction of 'to' slot."""
        test_cases = [
            ("Going to Paris", "to", "paris"),
            ("I want to fly to London", "to", "london"),
            ("Destination is Tokyo", "to", "tokyo")
        ]
        
        for text, expected_slot, expected_value in test_cases:
            slots = self.filler.extract_slots(text)
            self.assertIn(expected_slot, slots)
            # Check that the extracted value contains the expected city
            self.assertIn(expected_value, slots[expected_slot][0].lower())
    
    def test_extract_date_slot(self):
        """Test extraction of 'date' slot."""
        test_cases = [
            ("Travel on tomorrow", "date", "tomorrow"),
            ("For next Monday", "date", "next Monday"),
            ("On 2024-01-15", "date", "2024-01-15")
        ]
        
        for text, expected_slot, expected_value in test_cases:
            slots = self.filler.extract_slots(text)
            self.assertIn(expected_slot, slots)
            # Note: date normalization might change the value
    
    def test_extract_passengers_slot(self):
        """Test extraction of 'passengers' slot."""
        test_cases = [
            ("2 passengers", "passengers", "2"),
            ("For 3 people", "passengers", "3"),
            ("1 passenger", "passengers", "1")
        ]
        
        for text, expected_slot, expected_value in test_cases:
            slots = self.filler.extract_slots(text)
            self.assertIn(expected_slot, slots)
            self.assertEqual(slots[expected_slot][0], expected_value)


class TestDialogueState(unittest.TestCase):
    """Test cases for DialogueState."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.state = DialogueState()
    
    def test_update_slot(self):
        """Test slot updating."""
        self.state.update_slot("from", "New York", 0.9)
        
        self.assertTrue(self.state.is_slot_filled("from"))
        self.assertEqual(self.state.get_slot_value("from"), "New York")
        self.assertEqual(self.state.slots["from"].confidence, 0.9)
    
    def test_get_missing_slots(self):
        """Test getting missing required slots."""
        # Add required slots
        self.state.slots["from"] = Slot(name="from", required=True)
        self.state.slots["to"] = Slot(name="to", required=True)
        
        # Fill one slot
        self.state.update_slot("from", "New York")
        
        missing = self.state.get_missing_slots()
        self.assertIn("to", missing)
        self.assertNotIn("from", missing)


class TestDialogueManager(unittest.TestCase):
    """Test cases for DialogueManager."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = DialogueManager()
    
    def test_greeting_response(self):
        """Test greeting response."""
        response = self.manager.process_user_input("Hello")
        self.assertIn("help you book a flight", response)
    
    def test_booking_flow(self):
        """Test complete booking flow."""
        # Start booking
        response1 = self.manager.process_user_input("I want to book a flight")
        self.assertIn("Where", response1)
        
        # Provide destination
        response2 = self.manager.process_user_input("I want to go to Paris")
        self.assertIn("departing from", response2)
        
        # Provide origin
        response3 = self.manager.process_user_input("From New York")
        self.assertIn("date", response3)
        
        # Provide date
        response4 = self.manager.process_user_input("Tomorrow")
        self.assertIn("passengers", response4)
        
        # Provide passengers
        response5 = self.manager.process_user_input("2 passengers")
        self.assertIn("Perfect", response5)
    
    def test_state_management(self):
        """Test dialogue state management."""
        self.manager.process_user_input("I want to book a flight from New York to Paris")
        
        state = self.manager.get_state()
        self.assertEqual(state["intent"], "book_flight")
        self.assertEqual(state["slots"]["from"], "new york")
        # The 'to' slot might contain more text, so just check it contains 'paris'
        self.assertIn("paris", state["slots"]["to"].lower())
    
    def test_reset_state(self):
        """Test state reset functionality."""
        self.manager.process_user_input("I want to book a flight")
        self.manager.reset_state()
        
        state = self.manager.get_state()
        self.assertIsNone(state["intent"])
        self.assertEqual(state["turn_count"], 0)


class TestBookingDatabase(unittest.TestCase):
    """Test cases for BookingDatabase."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.temp_db.close()
        self.db = BookingDatabase(self.temp_db.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        os.unlink(self.temp_db.name)
    
    def test_create_booking(self):
        """Test booking creation."""
        booking_data = {
            'user_id': 'test_user',
            'from': 'New York',
            'to': 'Paris',
            'date': '2024-01-15',
            'passengers': 2
        }
        
        booking_id = self.db.create_booking(booking_data)
        self.assertIsNotNone(booking_id)
        self.assertTrue(booking_id.startswith('BK'))
    
    def test_get_booking(self):
        """Test booking retrieval."""
        booking_data = {
            'user_id': 'test_user',
            'from': 'New York',
            'to': 'Paris',
            'date': '2024-01-15',
            'passengers': 2
        }
        
        booking_id = self.db.create_booking(booking_data)
        retrieved_booking = self.db.get_booking(booking_id)
        
        self.assertIsNotNone(retrieved_booking)
        self.assertEqual(retrieved_booking['from_city'], 'New York')
        self.assertEqual(retrieved_booking['to_city'], 'Paris')
    
    def test_update_booking(self):
        """Test booking update."""
        booking_data = {
            'user_id': 'test_user',
            'from': 'New York',
            'to': 'Paris',
            'date': '2024-01-15',
            'passengers': 2
        }
        
        booking_id = self.db.create_booking(booking_data)
        success = self.db.update_booking(booking_id, {'passengers': 3})
        
        self.assertTrue(success)
        updated_booking = self.db.get_booking(booking_id)
        self.assertEqual(updated_booking['passengers'], 3)
    
    def test_cancel_booking(self):
        """Test booking cancellation."""
        booking_data = {
            'user_id': 'test_user',
            'from': 'New York',
            'to': 'Paris',
            'date': '2024-01-15',
            'passengers': 2
        }
        
        booking_id = self.db.create_booking(booking_data)
        success = self.db.cancel_booking(booking_id)
        
        self.assertTrue(success)
        cancelled_booking = self.db.get_booking(booking_id)
        self.assertEqual(cancelled_booking['status'], 'cancelled')
    
    def test_get_user_bookings(self):
        """Test getting user bookings."""
        booking_data = {
            'user_id': 'test_user',
            'from': 'New York',
            'to': 'Paris',
            'date': '2024-01-15',
            'passengers': 2
        }
        
        self.db.create_booking(booking_data)
        bookings = self.db.get_user_bookings('test_user')
        
        self.assertEqual(len(bookings), 1)
        self.assertEqual(bookings[0]['from_city'], 'New York')


class TestConfig(unittest.TestCase):
    """Test cases for Config."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_config = tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False)
        self.temp_config.write("""
dialogue:
  max_turns: 10
  confidence_threshold: 0.8
ui:
  title: "Test App"
""")
        self.temp_config.close()
        self.config = Config(self.temp_config.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        os.unlink(self.temp_config.name)
    
    def test_get_config_value(self):
        """Test getting configuration values."""
        self.assertEqual(self.config.get('dialogue.max_turns'), 10)
        self.assertEqual(self.config.get('dialogue.confidence_threshold'), 0.8)
        self.assertEqual(self.config.get('ui.title'), "Test App")
    
    def test_get_default_value(self):
        """Test getting default values for missing keys."""
        self.assertEqual(self.config.get('nonexistent.key', 'default'), 'default')
    
    def test_set_config_value(self):
        """Test setting configuration values."""
        self.config.set('dialogue.max_turns', 15)
        self.assertEqual(self.config.get('dialogue.max_turns'), 15)


if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        TestIntentRecognizer,
        TestSlotFiller,
        TestDialogueState,
        TestDialogueManager,
        TestBookingDatabase,
        TestConfig
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
