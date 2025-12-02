"""Sample app for Windows automation demo"""

import sys
import random

from faker import Faker
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMenuBar,
    QMenu,
    QTableWidget,
    QTableWidgetItem,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QListWidget as SimpleListWidget,
    QToolBar,
    QComboBox,
    QDateEdit,
    QTimeEdit,
    QTextEdit,
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, QDate, QTime

fake = Faker()


def get_providers():
    return ["Dr. " + fake.name() for _ in range(10)]


def get_rooms():
    return ["Room " + str(i) for i in range(1, 10)]


PROVIDERS = get_providers()
ROOMS = get_rooms()
STATUSES = ["Scheduled", "Checked In", "In Room", "Checked Out"]
REASONS = [
    "Sore throat",
    "Follow-up",
    "Annual physical",
    "New patient",
    "Headache",
    "Back pain",
    "Stomachache",
    "Other",
]


def get_dummy_appointments(num_appointments: int = 4) -> list[tuple[str, str, str, str, str, str]]:
    return [
        (
            f"{random.randint(8, 11):02d}:{random.randint(0, 59):02d} {random.choice(['AM', 'PM'])}",
            fake.name(),
            random.choice(STATUSES),
            random.choice(REASONS),
            random.choice(ROOMS),
            random.choice(PROVIDERS),
        )
        for _ in range(num_appointments)
    ]


class NewAppointmentDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("New Appointment")
        self.setObjectName("new_appointment_dialog")

        layout = QFormLayout(self)

        # Patient name
        self.patient_name_edit = QLineEdit(self)
        self.patient_name_edit.setObjectName("new_appt_patient_name")
        layout.addRow("Patient name:", self.patient_name_edit)

        # Date
        self.date_edit = QDateEdit(self)
        self.date_edit.setObjectName("new_appt_date")
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        layout.addRow("Date:", self.date_edit)

        # Time selector
        self.time_edit = QTimeEdit(self)
        self.time_edit.setObjectName("new_appt_time")
        self.time_edit.setTime(QTime.currentTime())
        self.time_edit.setDisplayFormat("hh:mm AP")  # Format: 08:30 AM
        layout.addRow("Time:", self.time_edit)

        # Provider
        self.provider_combo = QComboBox(self)
        self.provider_combo.setObjectName("new_appt_provider")
        self.provider_combo.addItems(PROVIDERS)
        layout.addRow("Provider:", self.provider_combo)

        # Reason / chief complaint
        self.reason_edit = QLineEdit(self)
        self.reason_edit.setObjectName("new_appt_reason")
        layout.addRow("Reason for visit:", self.reason_edit)

        # Status
        self.status_combo = QComboBox(self)
        self.status_combo.setObjectName("new_appt_status")
        self.status_combo.addItems(STATUSES)
        layout.addRow("Status:", self.status_combo)

        # Room
        self.room_combo = QComboBox(self)
        self.room_combo.setObjectName("new_appt_room")
        self.room_combo.addItems(["-"] + ROOMS)
        layout.addRow("Room:", self.room_combo)

        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal,
            self,
        )
        buttons.setObjectName("new_appt_button_box")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self):
        # Format time as "HH:MM AM/PM" to match the table format
        time_str = self.time_edit.time().toString("hh:mm AP")
        return {
            "patient": self.patient_name_edit.text(),
            "date": self.date_edit.date().toString("yyyy-MM-dd"),
            "time": time_str,
            "provider": self.provider_combo.currentText(),
            "reason": self.reason_edit.text(),
            "status": self.status_combo.currentText(),
            "room": self.room_combo.currentText(),
        }


class EncounterInfoDialog(QDialog):
    def __init__(self, encounter_data, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Patient Encounter Information")
        self.setObjectName("encounter_info_dialog")
        self.resize(500, 400)

        layout = QVBoxLayout(self)

        # Create form layout for encounter details
        form_layout = QFormLayout()

        # Patient name
        self.patient_label = QLabel(encounter_data.get("patient", "<Unknown>"))
        self.patient_label.setObjectName("encounter_patient_name")
        form_layout.addRow("Patient:", self.patient_label)

        # Time
        self.time_label = QLabel(encounter_data.get("time", "-"))
        self.time_label.setObjectName("encounter_time")
        form_layout.addRow("Time:", self.time_label)

        # Date
        self.date_label = QLabel(encounter_data.get("date", "-"))
        self.date_label.setObjectName("encounter_date")
        form_layout.addRow("Date:", self.date_label)

        # Status
        self.status_label = QLabel(encounter_data.get("status", "-"))
        self.status_label.setObjectName("encounter_status")
        form_layout.addRow("Status:", self.status_label)

        # Reason for visit
        self.reason_label = QLabel(encounter_data.get("reason", "-"))
        self.reason_label.setObjectName("encounter_reason")
        form_layout.addRow("Reason for visit:", self.reason_label)

        # Room
        self.room_label = QLabel(encounter_data.get("room", "-"))
        self.room_label.setObjectName("encounter_room")
        form_layout.addRow("Room:", self.room_label)

        # Provider
        self.provider_label = QLabel(encounter_data.get("provider", "-"))
        self.provider_label.setObjectName("encounter_provider")
        form_layout.addRow("Provider:", self.provider_label)

        # Notes section
        notes_label = QLabel("Encounter Notes:")
        self.notes_text = QTextEdit(self)
        self.notes_text.setObjectName("encounter_notes")
        self.notes_text.setPlaceholderText("Enter encounter notes here...")
        self.notes_text.setMinimumHeight(100)
        if encounter_data.get("notes"):
            self.notes_text.setPlainText(encounter_data.get("notes"))

        layout.addLayout(form_layout)
        layout.addWidget(notes_label)
        layout.addWidget(self.notes_text)

        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal,
            self,
        )
        buttons.setObjectName("encounter_button_box")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_notes(self):
        return self.notes_text.toPlainText()


class DemoEhrWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Mini EHR - Pywinauto Demo")
        self.setObjectName("main_ehr_window")
        self.resize(900, 600)

        # ---- Central layout with navigation + main area ----
        central = QWidget(self)
        central_layout = QHBoxLayout(central)

        # Left navigation pane (like NextGen's navigation list)
        self.nav_list = SimpleListWidget(self)
        self.nav_list.setObjectName("left_nav_list")
        self.nav_list.addItems(["Dashboard", "Patients", "Schedule", "Billing"])
        self.nav_list.setFixedWidth(150)

        # Right main area (split vertically: top filters, middle table, bottom details/log)
        right_container = QWidget(self)
        right_layout = QVBoxLayout(right_container)

        # Filters / header strip like patient tracker filters
        filter_bar = QWidget(self)
        filter_bar.setObjectName("filter_bar")
        filter_layout = QHBoxLayout(filter_bar)

        self.resource_combo = QComboBox(self)
        self.resource_combo.setObjectName("filter_resource_combo")
        self.resource_combo.addItems(["All Providers"] + PROVIDERS)
        filter_layout.addWidget(QLabel("Provider:", self))
        filter_layout.addWidget(self.resource_combo)

        self.view_combo = QComboBox(self)
        self.view_combo.setObjectName("filter_view_combo")
        self.view_combo.addItems(["Today", "This Week"])
        filter_layout.addWidget(QLabel("View:", self))
        filter_layout.addWidget(self.view_combo)

        self.date_edit = QDateEdit(self)
        self.date_edit.setObjectName("filter_date")
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        filter_layout.addWidget(QLabel("Date:", self))
        filter_layout.addWidget(self.date_edit)

        self.patient_search_edit = QLineEdit(self)
        self.patient_search_edit.setObjectName("filter_patient_search")
        self.patient_search_edit.setPlaceholderText("Search patient...")
        filter_layout.addWidget(self.patient_search_edit)

        # Status filter
        self.status_filter_combo = QComboBox(self)
        self.status_filter_combo.setObjectName("filter_status_combo")
        self.status_filter_combo.addItems(["All Statuses"] + STATUSES)
        filter_layout.addWidget(QLabel("Status:", self))
        filter_layout.addWidget(self.status_filter_combo)

        right_layout.addWidget(filter_bar)

        # Connect filter signals
        self.resource_combo.currentTextChanged.connect(self._apply_filters)
        self.view_combo.currentTextChanged.connect(self._apply_filters)
        self.date_edit.dateChanged.connect(self._apply_filters)
        self.patient_search_edit.textChanged.connect(self._apply_filters)
        self.status_filter_combo.currentTextChanged.connect(self._apply_filters)

        # Patient tracker table
        self.patient_table = QTableWidget(0, 6, self)
        self.patient_table.setObjectName("patient_tracker_table")
        self.patient_table.setHorizontalHeaderLabels(["Time", "Patient", "Status", "Reason", "Room", "Provider"])
        right_layout.addWidget(self.patient_table)

        # Simple detail / log list (like encounter / activity log)
        self.activity_log = QListWidget(self)
        self.activity_log.setObjectName("activity_log")
        right_layout.addWidget(QLabel("Activity / System Log:", self))
        right_layout.addWidget(self.activity_log)

        # Add left + right to main layout
        central_layout.addWidget(self.nav_list)
        central_layout.addWidget(right_container)
        self.setCentralWidget(central)

        # ---- Menus & toolbar ----
        self._create_menu_bar()
        self._create_tool_bar()

        # Store all appointment data for filtering
        self.all_appointments = []

        # Seed some dummy appointments
        self._populate_dummy_data()

    # ---------- Menus ----------

    def _create_menu_bar(self):
        menu_bar = QMenuBar(self)
        menu_bar.setObjectName("main_menu_bar")
        self.setMenuBar(menu_bar)

        # File menu
        file_menu = QMenu("File", self)
        file_menu.setObjectName("file_menu")
        menu_bar.addMenu(file_menu)

        self.action_new_patient = QAction("New Patient", self)
        self.action_new_patient.setObjectName("action_new_patient")
        self.action_new_patient.triggered.connect(self.on_new_patient)
        file_menu.addAction(self.action_new_patient)

        self.action_new_appointment = QAction("New Appointment", self)
        self.action_new_appointment.setObjectName("action_new_appointment")
        self.action_new_appointment.triggered.connect(self.on_new_appointment)
        file_menu.addAction(self.action_new_appointment)

        file_menu.addSeparator()

        self.action_exit = QAction("Exit", self)
        self.action_exit.setObjectName("action_exit")
        self.action_exit.triggered.connect(self.close)
        file_menu.addAction(self.action_exit)

        # Patient menu
        patient_menu = QMenu("Patient", self)
        patient_menu.setObjectName("patient_menu")
        menu_bar.addMenu(patient_menu)

        self.action_open_encounter = QAction("Open Encounter", self)
        self.action_open_encounter.setObjectName("action_open_encounter")
        self.action_open_encounter.triggered.connect(self.on_open_encounter)
        patient_menu.addAction(self.action_open_encounter)

    def _create_tool_bar(self):
        toolbar = QToolBar("Main Toolbar", self)
        toolbar.setObjectName("main_toolbar")
        self.addToolBar(toolbar)

        toolbar.addAction(self.action_new_patient)
        toolbar.addAction(self.action_new_appointment)
        toolbar.addAction(self.action_open_encounter)

    # ---------- Data / actions ----------

    def _populate_dummy_data(self):
        # a few dummy rows similar to NextGen's "Patient Tracker"
        dummy_rows = get_dummy_appointments(10)

        # Store all appointments
        self.all_appointments = dummy_rows.copy()

        # Add rows to table
        for row_data in dummy_rows:
            self._add_appointment_row(row_data)

        self.activity_log.addItem("Seeded dummy appointments for the day.")

    def _add_appointment_row(self, row_data):
        """Helper method to add a row to the table"""
        row = self.patient_table.rowCount()
        self.patient_table.insertRow(row)
        for col, value in enumerate(row_data):
            item = QTableWidgetItem(value)
            self.patient_table.setItem(row, col, item)

    def on_new_patient(self):
        # For now just log, but this is a hook for you to add another modal later
        self.activity_log.addItem("New patient workflow started (not implemented).")

    def on_new_appointment(self):
        dialog = NewAppointmentDialog(self)
        result = dialog.exec()

        if result == QDialog.Accepted:
            data = dialog.get_data()
            row_values = [
                data["time"],
                data["patient"],
                data["status"],
                data["reason"],
                data["room"],
                data["provider"],
            ]
            # Store in all_appointments for filtering
            self.all_appointments.append(tuple(row_values))
            # Add to table
            self._add_appointment_row(row_values)
            # Reapply filters to ensure new appointment is shown/hidden correctly
            self._apply_filters()

            self.activity_log.addItem(
                f"New appointment created for {data['patient']} at {data['time']} with {data['provider']}."
            )
        else:
            self.activity_log.addItem("New appointment dialog cancelled.")

    def on_open_encounter(self):
        row = self.patient_table.currentRow()
        if row < 0:
            self.activity_log.addItem("No patient selected to open encounter.")
            return

        # Extract all encounter data from the table row
        time_item = self.patient_table.item(row, 0)
        patient_item = self.patient_table.item(row, 1)
        status_item = self.patient_table.item(row, 2)
        reason_item = self.patient_table.item(row, 3)
        room_item = self.patient_table.item(row, 4)
        provider_item = self.patient_table.item(row, 5)

        encounter_data = {
            "time": time_item.text() if time_item else "-",
            "patient": patient_item.text() if patient_item else "<Unknown>",
            "status": status_item.text() if status_item else "-",
            "reason": reason_item.text() if reason_item else "<No reason>",
            "room": room_item.text() if room_item else "-",
            "provider": provider_item.text() if provider_item else "-",
            "date": self.date_edit.date().toString("yyyy-MM-dd"),
        }

        # Open the encounter info dialog
        dialog = EncounterInfoDialog(encounter_data, self)
        result = dialog.exec()

        if result == QDialog.Accepted:
            notes = dialog.get_notes()
            self.activity_log.addItem(f"Encounter opened for {encounter_data['patient']} ({encounter_data['reason']}).")
            if notes:
                self.activity_log.addItem(f"  Notes: {notes}")
        else:
            self.activity_log.addItem("Encounter dialog cancelled.")

    def _apply_filters(self):
        """Apply all active filters to the patient table"""
        # Get filter values
        provider_filter = self.resource_combo.currentText()
        patient_search = self.patient_search_edit.text().lower()
        status_filter = self.status_filter_combo.currentText()

        # Clear table
        self.patient_table.setRowCount(0)

        # Filter and add matching rows
        for row_data in self.all_appointments:
            time, patient, status, reason, room, provider = row_data

            # Provider filter
            if provider_filter != "All Providers" and provider != provider_filter:
                continue

            # Status filter
            if status_filter != "All Statuses" and status != status_filter:
                continue

            # Patient search filter
            if patient_search and patient_search not in patient.lower():
                continue

            # Date/View filter (for "Today" view, we'd filter by date)
            # Since we don't store dates in the table rows, we'll skip this
            # for now, but you could extend it if you add date columns

            # Add row if it passes all filters
            self._add_appointment_row(row_data)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = DemoEhrWindow()
    win.show()
    sys.exit(app.exec())
