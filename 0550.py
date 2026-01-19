"""
Project 550: Task-Oriented Dialogue System - Modernized Implementation

This is the original simple implementation that has been refactored and modernized.
The new implementation is located in the src/ directory with the following improvements:

- Modern architecture with proper separation of concerns
- Type hints and comprehensive docstrings
- Database integration for persistence
- Web interface (Streamlit) and CLI interface
- Configuration management
- Comprehensive test suite
- Logging and error handling

To use the modernized system, run:
- Web interface: streamlit run web_app/app.py
- CLI interface: python 0550_Task-Oriented_Dialogue_commands.py
- Tests: python tests/test_dialogue_system.py

This file is kept for reference and demonstrates the evolution from simple to sophisticated.
"""

from src.dialogue_system import DialogueManager
from src.database import BookingDatabase
from src.config import Config

def main():
    """Demonstrate the modernized dialogue system."""
    print("Project 550: Task-Oriented Dialogue System - Modernized")
    print("=" * 60)
    
    # Initialize the modern system
    config = Config()
    db = BookingDatabase(config.get("database.path"))
    dialogue_manager = DialogueManager()
    
    print("Modern Dialogue System Features:")
    print("- Intent recognition with confidence scores")
    print("- Automatic slot filling from natural language")
    print("- Stateful conversation management")
    print("- Database persistence")
    print("- Configuration management")
    print("- Comprehensive error handling")
    print("=" * 60)
    
    # Example conversation
    test_inputs = [
        "Hello, I want to book a flight",
        "I want to go to Paris",
        "From New York",
        "Tomorrow",
        "2 passengers"
    ]
    
    print("Example Conversation:")
    print("-" * 40)
    
    for i, user_input in enumerate(test_inputs, 1):
        print(f"Turn {i}:")
        print(f"User: {user_input}")
        
        response = dialogue_manager.process_user_input(user_input)
        print(f"Bot: {response}")
        
        # Show current state
        state = dialogue_manager.get_state()
        print(f"State: Intent={state['intent']}, Slots={state['slots']}")
        print("-" * 40)
    
    # Check if booking is complete
    if not dialogue_manager.state.get_missing_slots():
        booking_data = {
            'user_id': 'demo_user',
            'from': dialogue_manager.state.get_slot_value('from'),
            'to': dialogue_manager.state.get_slot_value('to'),
            'date': dialogue_manager.state.get_slot_value('date'),
            'passengers': int(dialogue_manager.state.get_slot_value('passengers') or 1)
        }
        
        booking_id = db.create_booking(booking_data)
        print(f"✅ Booking created successfully! Booking ID: {booking_id}")
    
    print("\nTo explore the full system:")
    print("1. Run the web interface: streamlit run web_app/app.py")
    print("2. Try the CLI: python 0550_Task-Oriented_Dialogue_commands.py")
    print("3. Run tests: python tests/test_dialogue_system.py")

if __name__ == "__main__":
    main()
