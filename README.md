# Windows Automation Demo - Mini EHR

A comprehensive Windows GUI automation project demonstrating how to automate a PySide6-based Electronic Health Record (EHR) application using Pywinauto. This project includes both a demo EHR application (`demo_app.py`) and an automation script (`pywinauto_demo.py`) that demonstrates various automation techniques.

## 🎯 Project Overview

This project showcases advanced Windows GUI automation capabilities, including:
- Automated form filling with complex controls (date/time pickers, combo boxes, text fields)
- Dialog interaction and management
- Table manipulation and data extraction
- Multi-criteria filtering
- Activity log scrolling and extraction
- Robust control identification using multiple strategies

## ✨ Features

### Demo EHR Application (`demo_app.py`)
- **Patient Appointment Management**: Create and manage patient appointments
- **Filtering System**: Filter appointments by provider, status, date, and patient name
- **Activity Logging**: Track all system activities and user actions
- **Encounter Management**: Open and manage patient encounters
- **Modern UI**: Built with PySide6 (Qt6) featuring a clean, professional interface

### Automation Script (`pywinauto_demo.py`)
- **Smart Control Discovery**: Automatically identifies UI controls using multiple strategies:
  - AutomationId-based identification
  - Label-based coordinate matching
  - Fallback index-based selection
- **Form Automation**: 
  - Fills complex forms with date/time pickers, combo boxes, and text fields
  - Handles QDateEdit and QTimeEdit controls with proper formatting
  - Robust field clearing and value setting
- **Appointment Creation**: Fully automated appointment creation workflow
- **Filtering**: Apply single or combined filters (patient + status + provider)
- **Activity Log Extraction**: Scrolls through and extracts all activity log entries
- **Error Handling**: Comprehensive error handling with fallback strategies

## 🛠️ Technologies Used

- **Python 3.12+**: Modern Python with type hints
- **PySide6**: Qt6 Python bindings for the demo application UI
- **Pywinauto**: Windows GUI automation library
- **Faker**: Generate realistic test data (patient names, etc.)
- **UIA Backend**: Uses Windows UI Automation (UIA) for reliable control access

## 📋 Prerequisites

- **Python 3.12 or higher**
- **Windows OS** (Windows 10/11 recommended)
- **pip** or **uv** package manager

## 🚀 Setup Instructions

### 1. Clone or Download the Project

```bash
cd win-automation
```

### 2. Install Dependencies

#### Using uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver written in Rust. It automatically manages virtual environments.

**Install uv** (if not already installed):
```bash
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or using pip
pip install uv
```

**Install dependencies and create virtual environment:**
```bash
uv sync
```

This will:
- Create a virtual environment automatically (if it doesn't exist)
- Install all dependencies from `pyproject.toml`
- Lock dependencies in `uv.lock`

**Run commands with uv:**
```bash
# Run the demo app
uv run python demo_app.py

# Run the automation script
uv run python pywinauto_demo.py
```

#### Using pip with Virtual Environment

**Create and activate virtual environment:**

On Windows (PowerShell):
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1
```

On Windows (Command Prompt):
```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate.bat
```

On Linux/Mac:
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate
```

**Install dependencies:**
```bash
pip install pyside6>=6.10.1 pywinauto>=0.6.9 faker>=24.2.0
```

**Note:** Always activate your virtual environment before running scripts when using pip!

### 3. Verify Installation

Run the demo application to ensure everything is set up correctly:

**With uv:**
```bash
uv run python demo_app.py
```

**With pip (virtual environment activated):**
```bash
python demo_app.py
```

You should see a window titled "Mini EHR - Pywinauto Demo" with a patient appointment interface.

## 🎮 How to Run

### Running the Demo Application

**With uv:**
```bash
uv run python demo_app.py
```

**With pip (ensure virtual environment is activated):**
```bash
python demo_app.py
```

This will launch the Mini EHR application where you can:
- Create new appointments
- Filter appointments
- View activity logs
- Open patient encounters

### Running the Automation Script

**With uv:**
```bash
uv run python pywinauto_demo.py
```

**With pip (ensure virtual environment is activated):**
```bash
python pywinauto_demo.py
```

The automation script will:
1. Launch or attach to the demo application
2. Create a new appointment with random patient data
3. Verify the appointment was created
4. Open an encounter dialog
5. Test various filtering combinations
6. Extract and display all activity log entries

## 📁 Project Structure

```
win-automation/
├── demo_app.py          # PySide6 demo EHR application
├── pywinauto_demo.py     # Automation script with all features
├── pyproject.toml        # Project dependencies and metadata
├── README.md            # This file
└── uv.lock              # Dependency lock file (if using uv)
```

## 🔧 Key Functions

### Control Discovery
- `discover_main_window_controls()`: Discovers and returns key controls from the main window
- `find_dialog_fields()`: Finds all input fields in a dialog using multiple strategies
- `find_control_by_label()`: Finds controls based on their associated label text

### Form Automation
- `fill_appointment_form()`: Fills all fields in the appointment form
- `fill_text_field()`: Generic function to fill text input fields
- `fill_date_edit()`: Fills date input fields with proper formatting
- `fill_time_edit()`: Fills time input fields with robust clearing mechanism
- `select_combo_value()`: Selects values in combo boxes with fallback strategies

### Workflow Functions
- `create_new_appointment()`: Complete workflow for creating a new appointment
- `open_encounter_for_last_appointment()`: Opens encounter dialog for the last appointment
- `verify_appointment_created()`: Verifies that an appointment was successfully created

### Filtering
- `apply_filters()`: Apply multiple filters simultaneously (patient, status, provider)
- `clear_filters()`: Clear all filters and reset to show all appointments
- `test_filters()`: Test individual and combined filter functionality

### Log Extraction
- `get_all_activity_log_entries()`: Scrolls through activity log and extracts all entries

## 💡 Usage Examples

### Basic Appointment Creation

```python
from pywinauto_demo import create_new_appointment, discover_main_window_controls

# Get main window controls
controls = discover_main_window_controls(main_window)
patient_table = controls["patient_table"]
activity_log = controls["activity_log"]

# Create a new appointment
patient_name, date_str, time_str, reason_str, status_str, provider_str, room_str = \
    create_new_appointment(main_window, patient_table, activity_log)
```

### Applying Filters

```python
from pywinauto_demo import apply_filters, clear_filters

# Filter by patient and status
apply_filters(main_window, patient_table, patient_search,
              patient_name="John, Doe", status_str="Scheduled")

# Filter by all three criteria
apply_filters(main_window, patient_table, patient_search,
              patient_name="John, Doe", 
              status_str="Scheduled", 
              provider_str="Dr. Joseph Cox")

# Clear all filters
clear_filters(main_window, patient_search)
```

### Extracting Activity Logs

```python
from pywinauto_demo import get_all_activity_log_entries

# Get all log entries (automatically scrolls through the log)
all_entries = get_all_activity_log_entries(activity_log)
for entry in all_entries:
    print(entry)
```

## 🎓 Learning Resources

This project demonstrates several advanced automation techniques:

1. **Control Identification Strategies**: Multiple fallback methods for finding UI controls
2. **Complex Control Handling**: Working with QDateEdit, QTimeEdit, and QComboBox controls
3. **Form Layout Matching**: Using coordinate-based matching for QFormLayout
4. **Scrolling and Extraction**: Extracting data from scrollable lists
5. **Error Handling**: Robust error handling with multiple fallback strategies
6. **Code Organization**: Clean, modular code structure with focused functions

## 🐛 Troubleshooting

### Application Not Found
If the automation script can't find the application:
- Ensure `demo_app.py` is in the same directory
- Check that Python is in your PATH
- Verify PySide6 is installed correctly

### Controls Not Found
If controls aren't being identified:
- Ensure the application window is fully loaded before automation
- Check that AutomationId values are set correctly in `demo_app.py`
- Try increasing wait times in the automation script

### Filtering Not Working
If filters aren't applying correctly:
- Verify the filter controls exist in the UI
- Check that filter values match exactly (case-sensitive)
- Ensure the table has refreshed after filter changes

## 📝 Notes

- The automation script uses the UIA backend for better reliability with modern Windows applications
- All timing delays are included to ensure UI elements are ready before interaction
- The script includes extensive debug output to help troubleshoot issues
- The demo application uses Faker to generate realistic test data

## 🤝 Contributing

Feel free to extend this project with additional automation features or improvements to the demo application!

## 📄 License

This project is provided as-is for educational and demonstration purposes.

