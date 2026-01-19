"""
Streamlit web interface for the dialogue system.
"""

import streamlit as st
import json
import uuid
from datetime import datetime
from typing import Dict, Any

from src.dialogue_system import DialogueManager
from src.database import BookingDatabase
from src.config import Config


class DialogueUI:
    """Streamlit UI for the dialogue system."""
    
    def __init__(self):
        """Initialize the UI."""
        self.config = Config()
        self.db = BookingDatabase(self.config.get("database.path"))
        self._setup_page()
    
    def _setup_page(self) -> None:
        """Setup Streamlit page configuration."""
        st.set_page_config(
            page_title=self.config.get("ui.title", "Flight Booking Assistant"),
            page_icon="✈️",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    
    def _get_session_id(self) -> str:
        """Get or create session ID."""
        if 'session_id' not in st.session_state:
            st.session_state.session_id = str(uuid.uuid4())
        return st.session_state.session_id
    
    def _get_dialogue_manager(self) -> DialogueManager:
        """Get or create dialogue manager."""
        if 'dialogue_manager' not in st.session_state:
            st.session_state.dialogue_manager = DialogueManager()
        return st.session_state.dialogue_manager
    
    def _save_conversation(self, user_input: str, bot_response: str) -> None:
        """Save conversation to session state."""
        if 'conversation_history' not in st.session_state:
            st.session_state.conversation_history = []
        
        st.session_state.conversation_history.append({
            'timestamp': datetime.now().isoformat(),
            'user': user_input,
            'bot': bot_response
        })
    
    def _display_conversation_history(self) -> None:
        """Display conversation history."""
        if 'conversation_history' in st.session_state:
            for i, message in enumerate(st.session_state.conversation_history):
                with st.chat_message("user"):
                    st.write(message['user'])
                
                with st.chat_message("assistant"):
                    st.write(message['bot'])
    
    def _display_current_state(self) -> None:
        """Display current dialogue state."""
        dialogue_manager = self._get_dialogue_manager()
        state = dialogue_manager.get_state()
        
        with st.expander("Current Booking State", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Intent:**", state.get('intent', 'None'))
                st.write("**Turn Count:**", state.get('turn_count', 0))
            
            with col2:
                st.write("**Missing Slots:**", state.get('missing_slots', []))
                st.write("**Last Updated:**", state.get('last_updated', 'Never'))
            
            st.write("**Slots:**")
            for slot_name, value in state.get('slots', {}).items():
                status = "✅" if value else "❌"
                st.write(f"{status} {slot_name.title()}: {value or 'Not filled'}")
    
    def _display_booking_history(self) -> None:
        """Display user's booking history."""
        user_id = st.session_state.get('user_id', 'anonymous')
        bookings = self.db.get_user_bookings(user_id)
        
        if bookings:
            st.subheader("Your Bookings")
            for booking in bookings:
                with st.expander(f"Booking {booking['booking_id']} - {booking['status']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**From:** {booking['from_city']}")
                        st.write(f"**To:** {booking['to_city']}")
                    
                    with col2:
                        st.write(f"**Date:** {booking['travel_date']}")
                        st.write(f"**Passengers:** {booking['passengers']}")
                    
                    if booking['status'] == 'pending':
                        if st.button(f"Cancel Booking {booking['booking_id']}", key=f"cancel_{booking['booking_id']}"):
                            if self.db.cancel_booking(booking['booking_id']):
                                st.success("Booking cancelled successfully!")
                                st.rerun()
    
    def _handle_user_input(self, user_input: str) -> None:
        """Handle user input and generate response."""
        if not user_input.strip():
            return
        
        dialogue_manager = self._get_dialogue_manager()
        
        # Process user input
        bot_response = dialogue_manager.process_user_input(user_input)
        
        # Save conversation
        self._save_conversation(user_input, bot_response)
        
        # Save dialogue state to database
        session_id = self._get_session_id()
        user_id = st.session_state.get('user_id', 'anonymous')
        state = dialogue_manager.get_state()
        self.db.save_dialogue_session(session_id, user_id, state)
        
        # Check if booking is complete and create booking
        if (dialogue_manager.state.intent and 
            dialogue_manager.state.intent.value == "book_flight" and
            not dialogue_manager.state.get_missing_slots()):
            
            # Create booking
            booking_data = {
                'user_id': user_id,
                'from': dialogue_manager.state.get_slot_value('from'),
                'to': dialogue_manager.state.get_slot_value('to'),
                'date': dialogue_manager.state.get_slot_value('date'),
                'passengers': int(dialogue_manager.state.get_slot_value('passengers') or 1),
                'metadata': {
                    'session_id': session_id,
                    'created_via': 'web_interface'
                }
            }
            
            booking_id = self.db.create_booking(booking_data)
            st.success(f"Booking created successfully! Booking ID: {booking_id}")
    
    def run(self) -> None:
        """Run the Streamlit application."""
        st.title("✈️ Flight Booking Assistant")
        st.markdown("I'm here to help you book a flight. Just tell me what you need!")
        
        # Sidebar
        with st.sidebar:
            st.header("Settings")
            
            # User ID input
            user_id = st.text_input("User ID", value=st.session_state.get('user_id', 'anonymous'))
            st.session_state.user_id = user_id
            
            # Reset conversation
            if st.button("Reset Conversation"):
                for key in ['dialogue_manager', 'conversation_history']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()
            
            # Debug info
            if self.config.get("ui.show_debug_info", False):
                st.header("Debug Info")
                st.json(self._get_dialogue_manager().get_state())
        
        # Main content
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Display conversation history
            self._display_conversation_history()
            
            # Chat input
            user_input = st.chat_input("Type your message here...")
            if user_input:
                self._handle_user_input(user_input)
                st.rerun()
        
        with col2:
            # Current state
            self._display_current_state()
            
            # Booking history
            self._display_booking_history()
        
        # Footer
        st.markdown("---")
        st.markdown("Built with ❤️ using Streamlit and modern NLP techniques")


def main():
    """Main function to run the Streamlit app."""
    ui = DialogueUI()
    ui.run()


if __name__ == "__main__":
    main()
