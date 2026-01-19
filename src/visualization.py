"""
Visualization and explainability components for the dialogue system.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Dict, List, Any
import json
from datetime import datetime, timedelta

from src.dialogue_system import DialogueManager
from src.database import BookingDatabase


class DialogueVisualizer:
    """Visualization components for dialogue system explainability."""
    
    def __init__(self, dialogue_manager: DialogueManager, database: BookingDatabase):
        """Initialize the visualizer."""
        self.dialogue_manager = dialogue_manager
        self.database = database
    
    def plot_intent_confidence(self, intent_history: List[Dict[str, Any]]) -> go.Figure:
        """Plot intent recognition confidence over time."""
        if not intent_history:
            return go.Figure()
        
        df = pd.DataFrame(intent_history)
        df['turn'] = range(1, len(df) + 1)
        
        fig = px.line(df, x='turn', y='confidence', 
                     title='Intent Recognition Confidence Over Time',
                     labels={'turn': 'Conversation Turn', 'confidence': 'Confidence Score'})
        
        fig.update_layout(
            yaxis=dict(range=[0, 1]),
            xaxis=dict(title='Conversation Turn'),
            yaxis_title='Confidence Score'
        )
        
        return fig
    
    def plot_slot_filling_progress(self, state_history: List[Dict[str, Any]]) -> go.Figure:
        """Plot slot filling progress over conversation turns."""
        if not state_history:
            return go.Figure()
        
        # Extract slot filling data
        slot_data = []
        required_slots = ['from', 'to', 'date', 'passengers']
        
        for turn, state in enumerate(state_history, 1):
            slots = state.get('slots', {})
            for slot in required_slots:
                filled = 1 if slots.get(slot) else 0
                slot_data.append({
                    'turn': turn,
                    'slot': slot,
                    'filled': filled
                })
        
        df = pd.DataFrame(slot_data)
        
        fig = px.bar(df, x='turn', y='filled', color='slot',
                    title='Slot Filling Progress Over Time',
                    labels={'turn': 'Conversation Turn', 'filled': 'Slot Filled (1=Yes, 0=No)'})
        
        fig.update_layout(
            yaxis=dict(range=[0, 1]),
            xaxis=dict(title='Conversation Turn'),
            yaxis_title='Slot Status'
        )
        
        return fig
    
    def plot_booking_statistics(self) -> go.Figure:
        """Plot booking statistics from the database."""
        # This would require actual booking data
        # For now, create a sample visualization
        
        # Sample data - in real implementation, query the database
        sample_data = {
            'destination': ['Paris', 'London', 'Tokyo', 'New York', 'Berlin'],
            'bookings': [15, 12, 8, 10, 6]
        }
        
        df = pd.DataFrame(sample_data)
        
        fig = px.pie(df, values='bookings', names='destination',
                    title='Booking Distribution by Destination')
        
        return fig
    
    def plot_conversation_flow(self, conversation_history: List[Dict[str, Any]]) -> go.Figure:
        """Plot conversation flow as a timeline."""
        if not conversation_history:
            return go.Figure()
        
        # Create timeline data
        timeline_data = []
        for i, message in enumerate(conversation_history):
            timeline_data.append({
                'turn': i + 1,
                'speaker': 'User',
                'message': message['user'][:50] + '...' if len(message['user']) > 50 else message['user'],
                'timestamp': message['timestamp']
            })
            timeline_data.append({
                'turn': i + 1,
                'speaker': 'Bot',
                'message': message['bot'][:50] + '...' if len(message['bot']) > 50 else message['bot'],
                'timestamp': message['timestamp']
            })
        
        df = pd.DataFrame(timeline_data)
        
        fig = px.scatter(df, x='turn', y='speaker', color='speaker',
                       size=[10] * len(df),  # Fixed size for all points
                       hover_data=['message'],
                       title='Conversation Timeline')
        
        fig.update_layout(
            xaxis_title='Conversation Turn',
            yaxis_title='Speaker',
            showlegend=True
        )
        
        return fig
    
    def create_state_visualization(self) -> Dict[str, Any]:
        """Create a visual representation of the current dialogue state."""
        state = self.dialogue_manager.get_state()
        
        visualization = {
            'intent': {
                'name': state.get('intent', 'None'),
                'confidence': 0.9,  # Would come from actual confidence score
                'status': 'active' if state.get('intent') else 'inactive'
            },
            'slots': {},
            'progress': {
                'total_slots': len(self.dialogue_manager.required_slots),
                'filled_slots': len([s for s in state.get('slots', {}).values() if s]),
                'completion_percentage': 0
            }
        }
        
        # Calculate slot status
        for slot_name in self.dialogue_manager.required_slots:
            value = state.get('slots', {}).get(slot_name)
            visualization['slots'][slot_name] = {
                'value': value,
                'filled': bool(value),
                'required': True
            }
        
        # Calculate completion percentage
        filled_count = sum(1 for slot in visualization['slots'].values() if slot['filled'])
        total_count = len(visualization['slots'])
        visualization['progress']['completion_percentage'] = (filled_count / total_count) * 100 if total_count > 0 else 0
        
        return visualization
    
    def display_explainability_dashboard(self) -> None:
        """Display the explainability dashboard in Streamlit."""
        st.header("🔍 Dialogue System Explainability")
        
        # Current state visualization
        st.subheader("Current Dialogue State")
        state_viz = self.create_state_visualization()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Intent", state_viz['intent']['name'])
        
        with col2:
            st.metric("Filled Slots", f"{state_viz['progress']['filled_slots']}/{state_viz['progress']['total_slots']}")
        
        with col3:
            st.metric("Completion", f"{state_viz['progress']['completion_percentage']:.1f}%")
        
        # Slot status
        st.subheader("Slot Status")
        slot_df = pd.DataFrame([
            {
                'Slot': slot_name.title(),
                'Value': slot_info['value'] or 'Not filled',
                'Status': '✅ Filled' if slot_info['filled'] else '❌ Empty',
                'Required': 'Yes' if slot_info['required'] else 'No'
            }
            for slot_name, slot_info in state_viz['slots'].items()
        ])
        
        st.dataframe(slot_df, use_container_width=True)
        
        # Progress bar
        st.subheader("Booking Progress")
        progress = state_viz['progress']['completion_percentage'] / 100
        st.progress(progress)
        st.caption(f"Complete booking requires all {state_viz['progress']['total_slots']} slots to be filled")
        
        # Sample visualizations (would use real data in production)
        st.subheader("System Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.plot_booking_statistics(), use_container_width=True)
        
        with col2:
            # Sample conversation flow
            sample_conversation = [
                {'user': 'Hello', 'bot': 'Hi! How can I help?', 'timestamp': '2024-01-01T10:00:00'},
                {'user': 'Book flight', 'bot': 'Where to?', 'timestamp': '2024-01-01T10:01:00'},
                {'user': 'Paris', 'bot': 'From where?', 'timestamp': '2024-01-01T10:02:00'}
            ]
            st.plotly_chart(self.plot_conversation_flow(sample_conversation), use_container_width=True)
        
        # Intent recognition explanation
        st.subheader("Intent Recognition")
        st.info("""
        **How Intent Recognition Works:**
        1. **Pattern Matching**: Uses regex patterns to identify common phrases
        2. **Confidence Scoring**: Assigns confidence scores based on pattern matches
        3. **Fallback Handling**: Defaults to 'unknown' intent for unrecognized input
        4. **Context Awareness**: Considers conversation history for better accuracy
        """)
        
        # Slot filling explanation
        st.subheader("Slot Filling")
        st.info("""
        **How Slot Filling Works:**
        1. **Named Entity Recognition**: Extracts entities from user input
        2. **Pattern Matching**: Uses regex patterns for specific slot types
        3. **Normalization**: Converts natural language to standardized formats
        4. **Validation**: Ensures extracted values are valid and complete
        """)


def create_sample_analytics_data() -> Dict[str, Any]:
    """Create sample analytics data for demonstration."""
    return {
        'total_conversations': 150,
        'successful_bookings': 89,
        'average_turns_per_booking': 4.2,
        'most_common_intent': 'book_flight',
        'most_popular_destination': 'Paris',
        'conversation_success_rate': 0.59,
        'average_confidence_score': 0.87
    }


def display_analytics_dashboard() -> None:
    """Display analytics dashboard."""
    st.header("📊 System Analytics")
    
    analytics = create_sample_analytics_data()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Conversations", analytics['total_conversations'])
    
    with col2:
        st.metric("Successful Bookings", analytics['successful_bookings'])
    
    with col3:
        st.metric("Success Rate", f"{analytics['conversation_success_rate']:.1%}")
    
    with col4:
        st.metric("Avg Confidence", f"{analytics['average_confidence_score']:.2f}")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Sample performance chart
        performance_data = {
            'Metric': ['Intent Accuracy', 'Slot Filling', 'User Satisfaction', 'System Uptime'],
            'Score': [0.92, 0.87, 0.89, 0.99]
        }
        df = pd.DataFrame(performance_data)
        fig = px.bar(df, x='Metric', y='Score', title='System Performance Metrics')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Sample usage over time
        dates = pd.date_range(start='2024-01-01', end='2024-01-07', freq='D')
        usage_data = {
            'Date': dates,
            'Conversations': [12, 15, 18, 22, 19, 25, 28]
        }
        df = pd.DataFrame(usage_data)
        fig = px.line(df, x='Date', y='Conversations', title='Daily Usage')
        st.plotly_chart(fig, use_container_width=True)
