# Task-Oriented Dialogue System

An implementation of a task-oriented dialogue system for flight booking using state-of-the-art NLP techniques and best practices.

## Features

- **Intent Recognition**: Rule-based and ML-powered intent classification
- **Slot Filling**: Automatic extraction of booking details from user input
- **Dialogue Management**: Stateful conversation flow with context awareness
- **Database Integration**: SQLite database for storing bookings and sessions
- **Web Interface**: Streamlit-based interactive web application
- **CLI Interface**: Command-line interface for batch processing
- **Configuration Management**: YAML-based configuration system
- **Comprehensive Testing**: Unit tests for all components
- **Logging**: Structured logging with configurable levels

## Installation

1. Clone the repository:
```bash
git clone https://github.com/kryptologyst/Task-Oriented-Dialogue-System.git
cd Task-Oriented-Dialogue-System
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create necessary directories:
```bash
mkdir -p logs data
```

## Usage

### Web Interface (Recommended)

Launch the Streamlit web application:

```bash
streamlit run web_app/app.py
```

Open your browser to `http://localhost:8501` and start chatting with the flight booking assistant!

### Command Line Interface

Run the interactive CLI:

```bash
python 0550_Task-Oriented_Dialogue_commands.py
```

Process batch input from a file:

```bash
python 0550_Task-Oriented_Dialogue_commands.py --batch input.txt --output results.json
```

### Programmatic Usage

```python
from src.dialogue_system import DialogueManager

# Initialize the dialogue manager
manager = DialogueManager()

# Process user input
response = manager.process_user_input("I want to book a flight from New York to Paris")
print(response)

# Get current state
state = manager.get_state()
print(state)
```

## Project Structure

```
0550_Task-Oriented_Dialogue_System/
├── src/                          # Source code
│   ├── __init__.py
│   ├── dialogue_system.py        # Core dialogue components
│   ├── config.py                 # Configuration management
│   └── database.py               # Database layer
├── web_app/                      # Web interface
│   └── app.py                    # Streamlit application
├── tests/                        # Test suite
│   └── test_dialogue_system.py   # Unit tests
├── config/                       # Configuration files
│   └── config.yaml               # Main configuration
├── data/                         # Data storage
│   └── bookings.db               # SQLite database
├── logs/                         # Log files
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
└── README.md                     # This file
```

## Configuration

The system uses YAML configuration files. Key settings include:

- **Dialogue Settings**: Maximum turns, timeout, required slots
- **Logging**: Log level, format, and file location
- **UI Settings**: Title, theme, debug information
- **Database**: Database type and path
- **NLP**: Model settings for advanced features

## Testing

Run the test suite:

```bash
python -m pytest tests/ -v
```

Or run specific test classes:

```bash
python tests/test_dialogue_system.py
```

## Supported Intents

- `book_flight`: Book a new flight
- `change_date`: Modify travel date
- `change_destination`: Change destination city
- `cancel_booking`: Cancel existing booking
- `get_info`: Get booking information
- `greeting`: Greet the assistant
- `goodbye`: End conversation

## Supported Slots

- `from`: Departure city
- `to`: Destination city
- `date`: Travel date
- `passengers`: Number of passengers

## Example Conversations

### Basic Booking Flow
```
User: Hello, I want to book a flight
Bot: Hello! I'm here to help you book a flight. Where would you like to go?

User: I want to go to Paris
Bot: Where are you departing from?

User: From New York
Bot: What date would you like to travel?

User: Tomorrow
Bot: How many passengers will be traveling?

User: 2 passengers
Bot: Perfect! I have your flight details:
- From: New York
- To: Paris
- Date: tomorrow
- Passengers: 2

Would you like me to confirm this booking?
```

### Modification Flow
```
User: Can I change the date to next Monday?
Bot: I've updated your flight date to next Monday. Is there anything else you'd like to change?

User: What's my current booking?
Bot: Here's your current booking information:
- From: New York
- To: Paris
- Date: next Monday
- Passengers: 2
```

## Advanced Features

### State Management
The system maintains conversation state across turns, allowing for:
- Context-aware responses
- Slot persistence
- Multi-turn conversations
- Session management

### Database Integration
- Automatic booking creation when all slots are filled
- Session persistence
- Booking history tracking
- User-specific data management

### Error Handling
- Graceful handling of unrecognized intents
- Robust slot filling with confidence scores
- Database transaction safety
- Input validation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with modern Python best practices
- Uses Streamlit for the web interface
- SQLite for data persistence
- Comprehensive test coverage with unittest
- YAML configuration management
# Task-Oriented-Dialogue-System
