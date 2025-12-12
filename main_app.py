import sys
import datetime
import csv
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QHeaderView, 
    QAbstractItemView, QTableWidgetItem, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt, QTimer, QDateTime, QLocale

# --- Import Classes and Helpers from local files ---
from database_manager import DatabaseManager
from utils import format_duration 

class TimeTrackerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Project Time Tracker")
        self.setGeometry(100, 100, 700, 550)
        
        # --- Initialization ---
        self.db = DatabaseManager()
        self.is_running = False
        self.current_start_time = None
        self.elapsed_seconds = 0
        self._setup_ui()
        self._setup_timer()
        self._load_history()

    def _setup_ui(self):
        """Initializes all widgets and sets up the layout."""
        main_layout = QVBoxLayout(self)

        # 1. Title and Timer
        title_label = QLabel("Time Tracker")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 20pt; font-weight: bold;")
        
        self.timer_label = QLabel("00:00:00")
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.timer_label.setStyleSheet("font-size: 52pt; color: #2ecc71;") 

        # 2. Control Layout (Task Input & Buttons)
        control_layout = QHBoxLayout()
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Enter Project/Task Name")
        
        self.start_button = QPushButton("Start")
        self.start_button.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold;")
        self.start_button.clicked.connect(self.start_tracking)
        
        self.stop_button = QPushButton("Stop")
        self.stop_button.setStyleSheet("background-color: #c0392b; color: white; font-weight: bold;")
        self.stop_button.setEnabled(False) 
        self.stop_button.clicked.connect(self.stop_tracking)

        control_layout.addWidget(self.task_input)
        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)
        
        # 3. History Table
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(['Task Name', 'Start Time', 'Stop Time', 'Duration'])
        self.history_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents) 
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents) 

        # 4. Export Button (Connected)
        self.export_button = QPushButton("Export Log to CSV")
        self.export_button.clicked.connect(self.export_to_csv)

        # --- Assemble Main Layout ---
        main_layout.addWidget(title_label)
        main_layout.addWidget(self.timer_label)
        main_layout.addLayout(control_layout)
        main_layout.addWidget(QLabel("\n--- Task History ---"))
        main_layout.addWidget(self.history_table)
        main_layout.addWidget(self.export_button)

    def _setup_timer(self):
        """Configures the QTimer to update every second."""
        self.timer = QTimer(self)
        self.timer.setInterval(1000) # 1 second interval
        self.timer.timeout.connect(self.update_timer)

    def update_timer(self):
        """Increments the counter and updates the timer display."""
        self.elapsed_seconds += 1
        self.timer_label.setText(format_duration(self.elapsed_seconds))

    def start_tracking(self):
        """Starts the timer and records the starting timestamp."""
        task_name = self.task_input.text().strip()
        if not task_name:
            QMessageBox.warning(self, "Input Required", "Please enter a name for the project or task.")
            return

        self.current_start_time = datetime.datetime.now().isoformat(timespec='seconds')
        self.elapsed_seconds = 0
        self.timer.start()
        self.is_running = True
        
        # Update UI state
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.task_input.setEnabled(False)

    def stop_tracking(self):
        """Stops the timer, calculates duration, saves log, and resets UI."""
        if not self.is_running:
            return

        self.timer.stop()
        stop_time = datetime.datetime.now().isoformat(timespec='seconds')
        duration = self.elapsed_seconds
        task_name = self.task_input.text()
        
        # Save to database
        self.db.save_log(task_name, self.current_start_time, stop_time, duration)
        
        # Reset state and UI
        self.is_running = False
        self.current_start_time = None
        self.timer_label.setText("00:00:00")
        self.task_input.clear()
        self.task_input.setEnabled(True)
        self.task_input.setPlaceholderText("Enter Project/Task Name")

        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        
        self._load_history() # Refresh the table after saving

    def _load_history(self):
        """Retrieves logs from the DB and populates the QTableWidget."""
        logs = self.db.get_all_logs()
        
        self.history_table.setRowCount(len(logs))
        for row_index, log in enumerate(logs):
            task_name, start_ts, stop_ts, duration_sec = log
            
            # Format timestamps for display
            try:
                start_dt = QDateTime.fromString(start_ts, Qt.DateFormat.ISODate)
                stop_dt = QDateTime.fromString(stop_ts, Qt.DateFormat.ISODate)
                
                # Use locale for user-friendly date/time display
                locale_format = QLocale().dateTimeFormat(QLocale.FormatType.ShortFormat) 
                display_start = start_dt.toString(locale_format)
                display_stop = stop_dt.toString(locale_format)
            except Exception:
                display_start = start_ts.replace('T', ' ')
                display_stop = stop_ts.replace('T', ' ')
                
            display_duration = format_duration(duration_sec)
            
            self.history_table.setItem(row_index, 0, QTableWidgetItem(task_name))
            self.history_table.setItem(row_index, 1, QTableWidgetItem(display_start))
            self.history_table.setItem(row_index, 2, QTableWidgetItem(display_stop))
            self.history_table.setItem(row_index, 3, QTableWidgetItem(display_duration))
            
        self.history_table.resizeRowsToContents()
        
    def export_to_csv(self):
        """Opens a file dialog and exports all database logs to a CSV file."""
        
        default_filename = f"TimeLog_{datetime.date.today().isoformat()}.csv"
        file_path, _ = QFileDialog.getSaveFileName(
            self, 
            "Save Time Log to CSV", 
            default_filename, 
            "CSV Files (*.csv);;All Files (*)"
        )

        if file_path:
            logs = self.db.get_all_logs()
            
            if not logs:
                QMessageBox.warning(self, "Export Failed", "No logs found to export.")
                return

            try:
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    
                    header = ['Task Name', 'Start Time (ISO)', 'Stop Time (ISO)', 'Duration (Seconds)', 'Duration (HH:MM:SS)']
                    writer.writerow(header)
                    
                    for log in logs:
                        task_name, start_ts, stop_ts, duration_sec = log
                        
                        row = [
                            task_name,
                            start_ts,
                            stop_ts,
                            duration_sec,
                            format_duration(duration_sec)
                        ]
                        writer.writerow(row)
                
                QMessageBox.information(
                    self, 
                    "Export Successful", 
                    f"Time log successfully saved to:\n{file_path}"
                )

            except Exception as e:
                QMessageBox.critical(
                    self, 
                    "Export Error", 
                    f"An error occurred while saving the file: {e}"
                )

    def closeEvent(self, event):
        """Ensures the database connection is closed when the app closes."""
        self.db.close()
        event.accept()

# --- Application Entry Point ---
if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = TimeTrackerApp()
    window.show()
    sys.exit(app.exec())
