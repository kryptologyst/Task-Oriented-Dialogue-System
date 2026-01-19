#!/usr/bin/env python3
"""
Final demonstration script for the modernized Task-Oriented Dialogue System.

This script demonstrates all the key features of the refactored system:
- Intent recognition and slot filling
- Stateful dialogue management
- Database persistence
- Configuration management
- Error handling and logging
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.dialogue_system import DialogueManager
from src.database import BookingDatabase
from src.config import Config
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def demonstrate_system():
    """Demonstrate the complete dialogue system."""
    print("🚀 Task-Oriented Dialogue System - Complete Demonstration")
    print("=" * 70)
    
    # Initialize components
    config = Config()
    db = BookingDatabase(config.get("database.path"))
    dialogue_manager = DialogueManager()
    
    print("\n📋 System Components Initialized:")
    print(f"✅ Configuration: {config.get('ui.title')}")
    print(f"✅ Database: {config.get('database.path')}")
    print(f"✅ Dialogue Manager: Ready")
    print(f"✅ Logging: {config.get('logging.level')}")
    
    # Test conversation scenarios
    scenarios = [
        {
            "name": "Complete Booking Flow",
            "inputs": [
                "Hello, I want to book a flight",
                "I want to go to Paris",
                "From New York",
                "Tomorrow",
                "2 passengers"
            ]
        },
        {
            "name": "Booking Modification",
            "inputs": [
                "Can I change the date to next Monday?",
                "What's my current booking?"
            ]
        },
        {
            "name": "Booking Cancellation",
            "inputs": [
                "Cancel my booking",
                "Thank you, goodbye"
            ]
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n🎭 Scenario {i}: {scenario['name']}")
        print("-" * 50)
        
        # Reset dialogue state for each scenario
        dialogue_manager.reset_state()
        
        for j, user_input in enumerate(scenario['inputs'], 1):
            print(f"\nTurn {j}:")
            print(f"👤 User: {user_input}")
            
            # Process input
            response = dialogue_manager.process_user_input(user_input)
            print(f"🤖 Bot: {response}")
            
            # Show current state
            state = dialogue_manager.get_state()
            print(f"📊 State: Intent={state['intent']}, Missing={state['missing_slots']}")
            
            # Check if booking is complete
            if not state['missing_slots'] and state['intent'] == 'book_flight':
                booking_data = {
                    'user_id': f'demo_user_{i}',
                    'from': state['slots']['from'],
                    'to': state['slots']['to'],
                    'date': state['slots']['date'],
                    'passengers': int(state['slots']['passengers'] or 1),
                    'metadata': {
                        'scenario': scenario['name'],
                        'created_via': 'demo_script'
                    }
                }
                
                booking_id = db.create_booking(booking_data)
                print(f"✅ Booking created: {booking_id}")
    
    # Show database statistics
    print(f"\n📊 Database Statistics:")
    print(f"✅ Database file: {config.get('database.path')}")
    print(f"✅ Bookings created: {len([f for f in os.listdir('data') if f.endswith('.db')])}")
    
    # Test configuration
    print(f"\n⚙️ Configuration Test:")
    print(f"✅ Max turns: {config.get('dialogue.max_turns')}")
    print(f"✅ Confidence threshold: {config.get('dialogue.confidence_threshold')}")
    print(f"✅ Required slots: {config.get('dialogue.required_slots')}")
    
    print(f"\n🎉 Demonstration Complete!")
    print(f"\nTo explore further:")
    print(f"1. Web Interface: streamlit run web_app/app.py")
    print(f"2. CLI Interface: python3 0550_Task-Oriented_Dialogue_commands.py")
    print(f"3. Run Tests: python3 tests/test_dialogue_system.py")
    print(f"4. View Database: Check data/bookings.db")

if __name__ == "__main__":
    demonstrate_system()
