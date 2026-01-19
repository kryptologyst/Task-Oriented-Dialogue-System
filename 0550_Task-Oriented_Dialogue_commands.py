"""
Command-line interface for the dialogue system.
"""

import argparse
import sys
import json
from typing import Optional
import uuid
from datetime import datetime

from src.dialogue_system import DialogueManager
from src.database import BookingDatabase
from src.config import Config


class DialogueCLI:
    """Command-line interface for the dialogue system."""
    
    def __init__(self):
        """Initialize the CLI."""
        self.config = Config()
        self.db = BookingDatabase(self.config.get("database.path"))
        self.dialogue_manager = DialogueManager()
        self.session_id = str(uuid.uuid4())
        self.user_id = "cli_user"
    
    def _save_session(self) -> None:
        """Save current dialogue session."""
        state = self.dialogue_manager.get_state()
        self.db.save_dialogue_session(self.session_id, self.user_id, state)
    
    def _create_booking_if_complete(self) -> Optional[str]:
        """Create booking if all required slots are filled."""
        if (self.dialogue_manager.state.intent and 
            self.dialogue_manager.state.intent.value == "book_flight" and
            not self.dialogue_manager.state.get_missing_slots()):
            
            booking_data = {
                'user_id': self.user_id,
                'from': self.dialogue_manager.state.get_slot_value('from'),
                'to': self.dialogue_manager.state.get_slot_value('to'),
                'date': self.dialogue_manager.state.get_slot_value('date'),
                'passengers': int(self.dialogue_manager.state.get_slot_value('passengers') or 1),
                'metadata': {
                    'session_id': self.session_id,
                    'created_via': 'cli'
                }
            }
            
            return self.db.create_booking(booking_data)
        
        return None
    
    def interactive_mode(self) -> None:
        """Run interactive dialogue mode."""
        print("✈️ Flight Booking Assistant")
        print("=" * 50)
        print("Hello! I'm here to help you book a flight.")
        print("Type 'quit', 'exit', or 'bye' to end the conversation.")
        print("Type 'help' for available commands.")
        print("=" * 50)
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("\nBot: Thank you for using our flight booking service. Have a great day!")
                    break
                
                if user_input.lower() == 'help':
                    self._show_help()
                    continue
                
                if user_input.lower() == 'status':
                    self._show_status()
                    continue
                
                if user_input.lower() == 'bookings':
                    self._show_bookings()
                    continue
                
                if not user_input:
                    continue
                
                # Process user input
                response = self.dialogue_manager.process_user_input(user_input)
                print(f"\nBot: {response}")
                
                # Save session
                self._save_session()
                
                # Check if booking is complete
                booking_id = self._create_booking_if_complete()
                if booking_id:
                    print(f"\n✅ Booking created successfully! Booking ID: {booking_id}")
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")
    
    def _show_help(self) -> None:
        """Show help information."""
        print("\nAvailable commands:")
        print("- help: Show this help message")
        print("- status: Show current booking status")
        print("- bookings: Show your booking history")
        print("- quit/exit/bye: End the conversation")
        print("\nYou can also just chat naturally! Try saying:")
        print("- 'I want to book a flight from New York to Paris'")
        print("- 'Change the date to tomorrow'")
        print("- 'What's my current booking?'")
    
    def _show_status(self) -> None:
        """Show current booking status."""
        state = self.dialogue_manager.get_state()
        
        print("\nCurrent Booking Status:")
        print(f"Intent: {state.get('intent', 'None')}")
        print(f"Turn Count: {state.get('turn_count', 0)}")
        print(f"Missing Slots: {state.get('missing_slots', [])}")
        
        print("\nSlots:")
        for slot_name, value in state.get('slots', {}).items():
            status = "✅" if value else "❌"
            print(f"  {status} {slot_name.title()}: {value or 'Not filled'}")
    
    def _show_bookings(self) -> None:
        """Show user's booking history."""
        bookings = self.db.get_user_bookings(self.user_id)
        
        if not bookings:
            print("\nNo bookings found.")
            return
        
        print(f"\nYour Bookings ({len(bookings)} total):")
        for booking in bookings:
            print(f"\nBooking ID: {booking['booking_id']}")
            print(f"Status: {booking['status']}")
            print(f"From: {booking['from_city']} → To: {booking['to_city']}")
            print(f"Date: {booking['travel_date']}")
            print(f"Passengers: {booking['passengers']}")
            print(f"Created: {booking['created_at']}")
    
    def batch_mode(self, input_file: str, output_file: Optional[str] = None) -> None:
        """Process batch input from file."""
        try:
            with open(input_file, 'r') as f:
                inputs = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"Error: Input file '{input_file}' not found.")
            return
        
        results = []
        
        print(f"Processing {len(inputs)} inputs...")
        
        for i, user_input in enumerate(inputs, 1):
            print(f"Processing {i}/{len(inputs)}: {user_input}")
            
            response = self.dialogue_manager.process_user_input(user_input)
            results.append({
                'input': user_input,
                'response': response,
                'state': self.dialogue_manager.get_state()
            })
            
            # Check if booking is complete
            booking_id = self._create_booking_if_complete()
            if booking_id:
                results[-1]['booking_id'] = booking_id
        
        # Save results
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"Results saved to {output_file}")
        else:
            print("\nResults:")
            for result in results:
                print(f"Input: {result['input']}")
                print(f"Response: {result['response']}")
                if 'booking_id' in result:
                    print(f"Booking Created: {result['booking_id']}")
                print("-" * 40)


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(description="Flight Booking Dialogue System CLI")
    parser.add_argument("--batch", help="Process batch input from file")
    parser.add_argument("--output", help="Output file for batch processing")
    parser.add_argument("--user-id", default="cli_user", help="User ID for the session")
    
    args = parser.parse_args()
    
    cli = DialogueCLI()
    cli.user_id = args.user_id
    
    if args.batch:
        cli.batch_mode(args.batch, args.output)
    else:
        cli.interactive_mode()


if __name__ == "__main__":
    main()
