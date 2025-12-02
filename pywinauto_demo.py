"""
This script is a demo of using pywinauto to automate the Mini EHR application.
It is a work in progress and is not fully functional.
"""

import os
import sys
import time
import subprocess
import random
from datetime import datetime
from typing import Any

from faker import Faker
from pywinauto import Application, Desktop
from pywinauto import timings

# Type hints for pywinauto controls - use Any since these classes may not be directly importable
ButtonControl = Any
ControlWrapper = Any
WindowControl = Any

fake = Faker()

PYTHON_EXE = sys.executable
APP_SCRIPT = os.path.join(os.path.dirname(__file__), "demo_app.py")


def get_or_launch_app():
    """
    Return (app, main_window_wrapper) for Mini EHR.
    - If the app is already running, attach to the most recent window.
    - Otherwise, launch it and wait for the window.
    """
    desktop = Desktop(backend="uia")

    # 1) Check for existing instances
    existing = [w for w in desktop.windows() if w.window_text().startswith("Mini EHR - Pywinauto Demo")]
    if existing:
        main = existing[-1]  # take the last (usually most recent)
        print("Found existing Mini EHR window (PID:", main.process_id(), ")")
        app = Application(backend="uia").connect(handle=main.handle)
        return app, main

    # 2) No existing window → launch a new one
    print("No existing instance found — launching app.")
    cmd = [PYTHON_EXE, APP_SCRIPT]
    proc = subprocess.Popen(cmd)
    print("Started app PID:", proc.pid)

    # Wait for the window to appear
    for _ in range(30):
        time.sleep(1)
        desktop = Desktop(backend="uia")  # refresh
        candidates = [w for w in desktop.windows() if w.window_text().startswith("Mini EHR - Pywinauto Demo")]
        if candidates:
            main = candidates[-1]
            print("Main window appeared:", main.window_text(), "PID:", main.process_id())
            app = Application(backend="uia").connect(handle=main.handle)
            return app, main

    raise RuntimeError("App was launched but main window never appeared.")


def find_button_by_text(root_wrapper: WindowControl, text: str) -> ButtonControl:
    """Find a Button under root whose window_text() == text."""
    buttons = root_wrapper.descendants(control_type="Button")
    print("Buttons under root:", [b.window_text() for b in buttons])
    for b in buttons:
        if b.window_text() == text:
            return b
    raise RuntimeError(f"Button with text '{text}' not found.")


def find_by_auto_id(root_wrapper: WindowControl, control_type: str, auto_id: str) -> ControlWrapper | None:
    """
    Try to find a control under root_wrapper by UIA AutomationId.
    Returns a wrapper or None.
    """
    for ctrl in root_wrapper.descendants(control_type=control_type):
        try:
            aid = ctrl.element_info.automation_id
        except Exception:
            aid = None
        if aid == auto_id:
            return ctrl
    return None


def get_combo_items(combo_wrapper: ControlWrapper) -> list[str]:
    """
    Get available items from a ComboBox control.
    Returns a list of item text strings.
    """
    items = []
    try:
        # Method 1: Try item_texts() method (most reliable for ComboBox)
        if hasattr(combo_wrapper, "item_texts"):
            try:
                items = combo_wrapper.item_texts()
                if items:
                    return items
            except Exception:
                pass

        # Method 2: Try to expand combo box and get list items
        try:
            was_expanded = False
            try:
                # Check if already expanded
                if combo_wrapper.is_expanded():
                    was_expanded = True
            except Exception:
                pass

            if not was_expanded:
                combo_wrapper.expand()
                time.sleep(0.3)  # Wait for dropdown to appear

            # Get items from the dropdown list
            list_items = combo_wrapper.descendants(control_type="ListItem")
            items = [item.window_text() for item in list_items if item.window_text()]

            # Collapse if we expanded it
            if not was_expanded:
                try:
                    combo_wrapper.collapse()
                    time.sleep(0.1)
                except Exception:
                    pass

            if items:
                return items
        except Exception as e:
            print(f"Warning: Could not expand combo to get items: {e}")

        # Method 3: Try getting items through the combo's children
        try:
            children = combo_wrapper.children()
            items = [child.window_text() for child in children if child.window_text()]
            if items:
                return items
        except Exception:
            pass

    except Exception as e:
        print(f"Warning: Could not get combo items: {e}")

    return items


def get_all_activity_log_entries(activity_log: ControlWrapper) -> list[str]:
    """
    Scroll through the activity log and extract all available log entries.
    Scrolls from top to bottom, stopping when no new entries are found.
    Returns a list of all log entry texts.
    """
    all_entries = []
    seen_entries = set()

    def get_current_items() -> list[str]:
        """Helper to get current visible items from the log."""
        current_items = []
        try:
            items = activity_log.items()
            for item in items:
                text = item.window_text()
                if text:
                    current_items.append(text)
        except Exception as e:
            print(f"Could not get items: {e}")
        return current_items

    try:
        # Click on the activity log to ensure it has focus
        print("Focusing on activity log...")
        activity_log.click_input()
        time.sleep(0.3)

        # Scroll to top first
        print("Scrolling to top...")
        activity_log.type_keys("{HOME}")
        time.sleep(0.3)

        # Get initial items at the top
        initial_items = get_current_items()
        for text in initial_items:
            if text not in seen_entries:
                all_entries.append(text)
                seen_entries.add(text)
        print(f"Found {len(initial_items)} items at top")

        # Scroll down progressively until no new items are found
        no_change_count = 0
        max_no_change = 3  # Stop after 3 scrolls with no new items
        scroll_count = 0
        max_scrolls = 100  # Safety limit

        print("Scrolling down to capture all entries...")
        while scroll_count < max_scrolls and no_change_count < max_no_change:
            # Record items before scroll
            items_before = set(get_current_items())

            # Scroll down
            try:
                # Try Page Down first
                activity_log.type_keys("{PGDN}")
                time.sleep(0.3)
            except Exception:
                try:
                    # Try arrow down multiple times
                    activity_log.type_keys("{DOWN}")
                    activity_log.type_keys("{DOWN}")
                    activity_log.type_keys("{DOWN}")
                    time.sleep(0.3)
                except Exception:
                    try:
                        # Try scroll method
                        activity_log.scroll("down", "page")
                        time.sleep(0.3)
                    except Exception:
                        print("Could not scroll, breaking")
                        break

            # Get items after scroll
            items_after = set(get_current_items())

            # Check if we found new items
            new_items = items_after - items_before
            if new_items:
                # Found new items, add them
                for text in new_items:
                    if text not in seen_entries:
                        all_entries.append(text)
                        seen_entries.add(text)
                print(f"Scroll {scroll_count + 1}: Found {len(new_items)} new items (total: {len(seen_entries)})")
                no_change_count = 0  # Reset counter
            else:
                # No new items found
                no_change_count += 1
                print(f"Scroll {scroll_count + 1}: No new items (no change_count: {no_change_count}/{max_no_change}")

            scroll_count += 1

        # Scroll to bottom to make sure we got everything
        print("Scrolling to bottom to capture any remaining items...")
        try:
            activity_log.type_keys("{END}")
            time.sleep(0.3)
            final_items = get_current_items()
            for text in final_items:
                if text not in seen_entries:
                    all_entries.append(text)
                    seen_entries.add(text)
            print(f"Found {len(final_items)} items at bottom")
        except Exception as e:
            print(f"Could not scroll to bottom: {e}")

        # Try getting all children directly as final fallback
        print("Trying to get all children directly...")
        try:
            children = activity_log.children()
            for child in children:
                try:
                    text = child.window_text()
                    if text and text not in seen_entries:
                        all_entries.append(text)
                        seen_entries.add(text)
                except Exception:
                    pass
        except Exception as e:
            print(f"Could not get children: {e}")

    except Exception as e:
        print(f"Error extracting activity log entries: {e}")
        import traceback
        traceback.print_exc()

    print(f"Extracted {len(all_entries)} total activity log entries")
    return all_entries


def discover_main_window_controls(main_wrapper: WindowControl) -> dict[str, Any]:
    """
    Discover and return key controls from the main window.
    Returns a dictionary with: nav_list, activity_log, patient_table, patient_search, all_buttons
    """
    # Lists (nav + activity log)
    lists = main_wrapper.descendants(control_type="List")
    print("Found List controls under main:", len(lists))
    for lst in lists:
        items = [c.window_text() for c in lst.children()]
        print("  List items:", items)

    # Nav list
    nav_list = None
    for lst in lists:
        items = [c.window_text() for c in lst.children()]
        if {"Dashboard", "Patients", "Schedule", "Billing"}.issubset(set(items)):
            nav_list = lst
            print("Identified nav list.")
            break

    # Activity log
    activity_log = None
    for lst in lists:
        items = [c.window_text() for c in lst.children()]
        if any("Seeded dummy appointments" in t for t in items):
            activity_log = lst
            print("Identified activity log.")
            break

    if activity_log is None and len(lists) > 1:
        for lst in lists:
            if lst is not nav_list:
                activity_log = lst
                print("Activity log fallback selected.")
                break

    if activity_log is None:
        raise RuntimeError("Could not identify activity log list.")

    # Patient tracker table
    tables = main_wrapper.descendants(control_type="Table")
    if not tables:
        raise RuntimeError("No Table control found under the main window.")
    patient_table = tables[0]
    print("Patient table found:", patient_table)

    # Patient search
    edits = main_wrapper.descendants(control_type="Edit")
    print("Top-level Edit controls:", [e.window_text() for e in edits])
    patient_search = edits[-1] if edits else None
    for e in edits:
        name = e.window_text()
        if "Search" in name or "patient" in name:
            patient_search = e
            break

    # Buttons
    all_buttons = main_wrapper.descendants(control_type="Button")
    print("Found Button controls:", [b.window_text() for b in all_buttons])

    return {
        "nav_list": nav_list,
        "activity_log": activity_log,
        "patient_table": patient_table,
        "patient_search": patient_search,
        "all_buttons": all_buttons,
    }


def find_new_appointment_dialog(main_wrapper: WindowControl) -> WindowControl:
    """
    After clicking 'New Appointment', find the dialog wrapper with title 'New Appointment'.
    We look both among top-level windows and among descendants of main.
    """
    desktop = Desktop(backend="uia")
    dlg = None

    for _ in range(60):  # up to ~30 seconds (0.5s interval)
        # 1) Check top-level windows
        for w in desktop.windows():
            if w.window_text() == "New Appointment":
                dlg = w
                break

        if dlg:
            break

        # 2) Check descendants under main (in case it's not top-level)
        for ctrl in main_wrapper.descendants():
            if ctrl.window_text() == "New Appointment":
                dlg = ctrl
                break

        if dlg:
            break

        time.sleep(0.5)
        desktop = Desktop(backend="uia")  # refresh

    if dlg is None:
        raise RuntimeError("Could not find 'New Appointment' dialog after clicking the button.")

    print("New Appointment dialog found:", dlg, "| title:", dlg.window_text())
    return dlg


def find_control_by_label_text(
    dlg: WindowControl,
    exact_label_text: str,
    control_types: list[str],
    dlg_edits: list[ControlWrapper],
    dlg_spinners: list[ControlWrapper],
    dlg_combos: list[ControlWrapper],
    dlg_labels: list[ControlWrapper],
) -> ControlWrapper | None:
    """Find a control associated with a label using coordinate-based matching."""
    matching_labels = []
    for label in dlg_labels:
        label_text = label.window_text().strip()
        label_text_clean = label_text.rstrip(":")
        if label_text_clean.lower() == exact_label_text.lower():
            matching_labels.append(label)

    if not matching_labels:
        return None

    label = matching_labels[0]
    print(f"Found label '{exact_label_text}' - searching for associated control...")

    try:
        label_rect = label.rectangle()
        label_right = label_rect.left + label_rect.width()
        label_center_y = (label_rect.top + label_rect.bottom) / 2

        candidates = []
        for ctrl_type in control_types:
            if ctrl_type == "Edit":
                controls_to_check = dlg_edits
            elif ctrl_type == "Spinner":
                controls_to_check = dlg_spinners
            elif ctrl_type == "ComboBox":
                controls_to_check = dlg_combos
            else:
                continue

            for ctrl in controls_to_check:
                try:
                    ctrl_rect = ctrl.rectangle()
                    ctrl_left = ctrl_rect.left
                    ctrl_center_y = (ctrl_rect.top + ctrl_rect.bottom) / 2

                    if ctrl_left > label_right:
                        vertical_distance = abs(ctrl_center_y - label_center_y)
                        if vertical_distance < 30:
                            horizontal_distance = ctrl_left - label_right
                            candidates.append((ctrl, horizontal_distance, vertical_distance))
                except Exception:
                    continue

        if candidates:
            candidates.sort(key=lambda x: (x[1], x[2]))
            best_match = candidates[0][0]
            print(f"  -> Found control at distance {candidates[0][1]}px right, {candidates[0][2]}px vertical")
            return best_match

    except Exception as e:
        print(f"Error in coordinate-based matching: {e}")

    # Fallback: find control after label in descendants
    all_controls = dlg.descendants()
    label_idx = None
    for i, ctrl in enumerate(all_controls):
        if ctrl == label:
            label_idx = i
            break

    if label_idx is not None:
        for i in range(label_idx + 1, min(label_idx + 15, len(all_controls))):
            ctrl = all_controls[i]
            for ctrl_type in control_types:
                if ctrl_type == "Edit" and ctrl in dlg_edits:
                    print(f"  -> Found control using fallback method (index {i})")
                    return ctrl
                elif ctrl_type == "Spinner" and ctrl in dlg_spinners:
                    print(f"  -> Found control using fallback method (index {i})")
                    return ctrl
                elif ctrl_type == "ComboBox" and ctrl in dlg_combos:
                    print(f"  -> Found control using fallback method (index {i})")
                    return ctrl

    return None


def fill_text_field(field: ControlWrapper, value: str, field_name: str) -> None:
    """Fill a text field with the given value."""
    if field is None:
        print(f"WARNING: {field_name} not found.")
        return
    try:
        field.click_input()
        time.sleep(0.2)
        field.set_text("")
        time.sleep(0.1)
        field.type_keys(value, with_spaces=True)
        time.sleep(0.2)
        current_text = field.window_text()
        if value.lower() not in current_text.lower():
            print(f"WARNING: {field_name} may not have been set correctly. Expected '{value}', got '{current_text}'")
        print(f"Set {field_name}: {value} (current: {current_text})")
    except Exception as e:
        print(f"Error setting {field_name}: {e}")


def fill_date_edit(date_edit: ControlWrapper, date_str: str) -> None:
    """Fill a QDateEdit field with the given date (MM/dd/yyyy format)."""
    if date_edit is None:
        print("WARNING: Date edit not found.")
        return
    try:
        date_edit.click_input()
        time.sleep(0.3)
        date_edit.type_keys("^a")
        time.sleep(0.1)
        date_edit.type_keys(date_str)
        time.sleep(0.2)
        date_edit.type_keys("{TAB}")
        time.sleep(0.2)
        print(f"Set date: {date_str}")
    except Exception as e:
        print(f"Error setting date ({e}), trying set_text...")
        try:
            date_edit.set_text(date_str)
            time.sleep(0.2)
            print(f"Set date via set_text: {date_str}")
        except Exception as e2:
            print(f"Date set_text failed: {e2}")


def fill_time_edit(time_edit: ControlWrapper, time_str: str) -> None:
    """Fill a QTimeEdit field with the given time (hh:mm AM/PM format)."""
    if time_edit is None:
        print("WARNING: Time edit not found.")
        return
    try:
        time_edit.click_input()
        time.sleep(0.3)
        time_parts = time_str.split()
        time_part = time_parts[0] if time_parts else time_str
        am_pm = time_parts[1] if len(time_parts) > 1 else ""
        if ":" in time_part:
            hours, minutes = time_part.split(":")
        else:
            hours = time_part[:2] if len(time_part) >= 2 else time_part
            minutes = time_part[2:] if len(time_part) > 2 else "00"
        print(f"Parsed time - Hours: {hours}, Minutes: {minutes}, AM/PM: {am_pm}")
        time_edit.type_keys("{HOME}")
        time.sleep(0.1)
        time_edit.type_keys("{DELETE}")
        time.sleep(0.1)
        time_edit.type_keys("{DELETE}")
        time.sleep(0.1)
        time_edit.type_keys(hours)
        time.sleep(0.1)
        time_edit.type_keys(":")
        time.sleep(0.1)
        time_edit.type_keys(minutes)
        time.sleep(0.1)
        if am_pm:
            time_edit.type_keys(" ")
            time.sleep(0.1)
            time_edit.type_keys(am_pm)
            time.sleep(0.2)
        try:
            current_text = time_edit.window_text()
            if hours not in current_text or minutes not in current_text:
                print(f"WARNING: Time may not have been set correctly. Expected '{time_str}', got '{current_text}'")
            else:
                print(f"Set time: {time_str} (verified: {current_text})")
        except Exception:
            print(f"Set time: {time_str} (verification unavailable)")
    except Exception as e:
        print(f"Error setting time ({e}), trying alternative...")
        try:
            time_edit.click_input()
            time.sleep(0.3)
            time_edit.type_keys("{HOME}")
            time.sleep(0.1)
            time_edit.type_keys("{DELETE}")
            time.sleep(0.1)
            time_edit.type_keys("{DELETE}")
            time.sleep(0.1)
            time_edit.type_keys(time_str.replace(" ", ""))
            time.sleep(0.2)
            print(f"Set time via fallback: {time_str}")
        except Exception as e2:
            print(f"Time setting failed: {e2}")


def select_combo_value(combo: ControlWrapper, value: str, combo_name: str) -> None:
    """Select a value in a ComboBox."""
    if combo is None:
        print(f"WARNING: {combo_name} combo not found.")
        return
    try:
        combo.click_input()
        time.sleep(0.2)
        combo.select(value)
        time.sleep(0.2)
        print(f"Selected {combo_name}: {value}")
    except Exception as e:
        print(f"{combo_name} combo .select failed ({e}), trying expand + type_keys...")
        try:
            if not combo.is_expanded():
                combo.expand()
                time.sleep(0.3)
            combo.type_keys(value, with_spaces=True)
            time.sleep(0.2)
            combo.type_keys("{ENTER}")
            time.sleep(0.2)
        except Exception as e2:
            print(f"{combo_name} combo fallback failed: {e2}")


def find_dialog_fields(dlg: WindowControl) -> dict[str, Any]:
    """
    Find all fields in the New Appointment dialog using AutomationId and label matching.
    Returns a dictionary with all found controls.
    """
    dlg_edits = dlg.descendants(control_type="Edit")
    dlg_spinners = dlg.descendants(control_type="Spinner")
    dlg_combos = dlg.descendants(control_type="ComboBox")
    dlg_labels = dlg.descendants(control_type="Text")

    print("\n=== All Labels Found ===")
    for label in dlg_labels:
        try:
            label_text = label.window_text().strip()
            if label_text:
                print(f"  Label: '{label_text}'")
        except Exception:
            pass
    print("=======================\n")

    # Helper function inside (uses closure for dlg_* variables)
    def find_control_by_label_text_local(exact_label_text: str, control_types: list[str]):
        matching_labels = []
        for label in dlg_labels:
            label_text = label.window_text().strip()
            label_text_clean = label_text.rstrip(":")
            if label_text_clean.lower() == exact_label_text.lower():
                matching_labels.append(label)
        if not matching_labels:
            return None
        label = matching_labels[0]
        print(f"Found label '{exact_label_text}' - searching for associated control...")
        try:
            label_rect = label.rectangle()
            label_right = label_rect.left + label_rect.width()
            label_center_y = (label_rect.top + label_rect.bottom) / 2
            candidates = []
            for ctrl_type in control_types:
                if ctrl_type == "Edit":
                    controls_to_check = dlg_edits
                elif ctrl_type == "Spinner":
                    controls_to_check = dlg_spinners
                elif ctrl_type == "ComboBox":
                    controls_to_check = dlg_combos
                else:
                    continue
                for ctrl in controls_to_check:
                    try:
                        ctrl_rect = ctrl.rectangle()
                        ctrl_left = ctrl_rect.left
                        ctrl_center_y = (ctrl_rect.top + ctrl_rect.bottom) / 2
                        if ctrl_left > label_right:
                            vertical_distance = abs(ctrl_center_y - label_center_y)
                            if vertical_distance < 30:
                                horizontal_distance = ctrl_left - label_right
                                candidates.append((ctrl, horizontal_distance, vertical_distance))
                    except Exception:
                        continue
            if candidates:
                candidates.sort(key=lambda x: (x[1], x[2]))
                best_match = candidates[0][0]
                print(f"  -> Found control at distance {candidates[0][1]}px right, {candidates[0][2]}px vertical")
                return best_match
        except Exception as e:
            print(f"Error in coordinate-based matching: {e}")
        all_controls = dlg.descendants()
        label_idx = None
        for i, ctrl in enumerate(all_controls):
            if ctrl == label:
                label_idx = i
                break
        if label_idx is not None:
            for i in range(label_idx + 1, min(label_idx + 15, len(all_controls))):
                ctrl = all_controls[i]
                for ctrl_type in control_types:
                    if ctrl_type == "Edit" and ctrl in dlg_edits:
                        print(f"  -> Found control using fallback method (index {i})")
                        return ctrl
                    elif ctrl_type == "Spinner" and ctrl in dlg_spinners:
                        print(f"  -> Found control using fallback method (index {i})")
                        return ctrl
                    elif ctrl_type == "ComboBox" and ctrl in dlg_combos:
                        print(f"  -> Found control using fallback method (index {i})")
                        return ctrl
        return None

    # Try AutomationId first, then use labels
    patient_edit = find_by_auto_id(dlg, "Edit", "new_appt_patient_name")
    if patient_edit is None:
        patient_edit = find_control_by_label_text_local("Patient name", ["Edit"])
    date_edit = find_by_auto_id(dlg, "Spinner", "new_appt_date")
    if date_edit is None:
        date_edit = find_by_auto_id(dlg, "Edit", "new_appt_date")
    if date_edit is None:
        date_edit = find_control_by_label_text_local("Date", ["Spinner", "Edit"])
    time_edit = find_by_auto_id(dlg, "Spinner", "new_appt_time")
    if time_edit is None:
        time_edit = find_by_auto_id(dlg, "Edit", "new_appt_time")
    if time_edit is None:
        time_edit = find_control_by_label_text_local("Time", ["Spinner", "Edit"])
    reason_edit = find_by_auto_id(dlg, "Edit", "new_appt_reason")
    if reason_edit is None:
        reason_edit = find_control_by_label_text_local("Reason for visit", ["Edit"])
        if reason_edit is None:
            reason_edit = find_control_by_label_text_local("Reason", ["Edit"])
    provider_combo = find_by_auto_id(dlg, "ComboBox", "new_appt_provider")
    if provider_combo is None:
        provider_combo = find_control_by_label_text_local("Provider", ["ComboBox"])
    status_combo = find_by_auto_id(dlg, "ComboBox", "new_appt_status")
    if status_combo is None:
        status_combo = find_control_by_label_text_local("Status", ["ComboBox"])
    room_combo = find_by_auto_id(dlg, "ComboBox", "new_appt_room")
    if room_combo is None:
        room_combo = find_control_by_label_text_local("Room", ["ComboBox"])

    # Fallbacks
    if patient_edit is None and dlg_edits:
        patient_edit = dlg_edits[0]
    if date_edit is None and dlg_spinners:
        date_edit = dlg_spinners[0]
    if time_edit is None and len(dlg_spinners) > 1:
        time_edit = dlg_spinners[1]
    elif time_edit is None and dlg_spinners:
        time_edit = dlg_spinners[0]
    if reason_edit is None:
        assigned_edits = [patient_edit] if patient_edit else []
        remaining_edits = [e for e in dlg_edits if e not in assigned_edits]
        if remaining_edits:
            reason_edit = remaining_edits[-1]
    if provider_combo is None and dlg_combos:
        provider_combo = dlg_combos[0]
    if status_combo is None and len(dlg_combos) > 1:
        status_combo = dlg_combos[1]
    if room_combo is None and len(dlg_combos) > 2:
        room_combo = dlg_combos[2]

    return {
        "patient_edit": patient_edit,
        "date_edit": date_edit,
        "time_edit": time_edit,
        "reason_edit": reason_edit,
        "provider_combo": provider_combo,
        "status_combo": status_combo,
        "room_combo": room_combo,
    }


def select_combo_values(provider_combo: ControlWrapper, room_combo: ControlWrapper) -> tuple[str | None, str | None]:
    """Select provider and room values from combo boxes. Returns (provider_str, room_str)."""
    provider_str = None
    if provider_combo is not None:
        available_providers = get_combo_items(provider_combo)
        print(f"Available providers: {available_providers}")
        if available_providers:
            provider_str = random.choice(available_providers)
            print(f"Selected provider: {provider_str}")
    room_str = None
    if room_combo is not None:
        available_rooms = get_combo_items(room_combo)
        print(f"Available rooms: {available_rooms}")
        if available_rooms:
            room_options = [r for r in available_rooms if r != "-"]
            if "Room 5" in available_rooms:
                room_str = "Room 5"
            elif room_options:
                room_str = random.choice(room_options)
            else:
                room_str = available_rooms[0]
            print(f"Selected room: {room_str}")
    return provider_str, room_str


def fill_appointment_form(
    fields: dict[str, Any],
    patient_name: str,
    date_str: str,
    time_str: str,
    reason_str: str,
    status_str: str,
    provider_str: str | None,
    room_str: str | None,
) -> None:
    """Fill all fields in the appointment form."""
    # Verify patient and reason are different
    if fields["patient_edit"] and fields["reason_edit"] and fields["patient_edit"] == fields["reason_edit"]:
        raise RuntimeError("Field identification failed: patient and reason edits are the same")

    fill_text_field(fields["patient_edit"], patient_name, "patient name")
    fill_date_edit(fields["date_edit"], date_str)
    fill_time_edit(fields["time_edit"], time_str)
    fill_text_field(fields["reason_edit"], reason_str, "reason")
    select_combo_value(fields["provider_combo"], provider_str, "provider")
    select_combo_value(fields["status_combo"], status_str, "status")
    select_combo_value(fields["room_combo"], room_str, "room")
    print("Filled new appointment dialog fields (as far as possible).")


def verify_appointment_created(
    patient_table: ControlWrapper,
    patient_name: str,
    time_str: str,
    status_str: str,
    reason_str: str,
    room_str: str | None,
) -> None:
    """Verify that the appointment was created and appears in the table."""

    def _row_count_increased() -> bool:
        try:
            rc = patient_table.iface_table.RowCount
        except Exception:
            cells = patient_table.children(control_type="DataItem")
            rc = len(cells) // 6
        print("Current row count:", rc)
        return rc >= 5

    print("Waiting for row count >= 5...")
    timings.wait_until_passes(30, 1.0, _row_count_increased)

    try:
        total_rows = patient_table.iface_table.RowCount
        total_cols = patient_table.iface_table.ColumnCount
    except Exception:
        cells = patient_table.children(control_type="DataItem")
        total_cols = 6
        total_rows = len(cells) // total_cols

    print(f"Table rows: {total_rows}, columns: {total_cols}")
    cells = patient_table.children(control_type="DataItem")
    last_row_index = total_rows - 1
    last_row_cells = cells[last_row_index * total_cols: (last_row_index + 1) * total_cols]
    last_row_values = [c.window_text() for c in last_row_cells]
    print("Last row values:", last_row_values)

    if len(last_row_values) >= 6:
        if last_row_values[0] != time_str:
            print(f"WARNING: Expected time {time_str!r}, got {last_row_values[0]!r}")
        if last_row_values[1] != patient_name:
            print(f"WARNING: Expected patient {patient_name!r}, got {last_row_values[1]!r}")
        if last_row_values[2] != status_str:
            print(f"WARNING: Expected status {status_str!r}, got {last_row_values[2]!r}")
        if last_row_values[3] != reason_str:
            print(f"WARNING: Expected reason {reason_str!r}, got {last_row_values[3]!r}")
        if len(last_row_values) > 4 and last_row_values[4] != room_str:
            print(f"WARNING: Expected room {room_str!r}, got {last_row_values[4]!r}")


def handle_encounter_dialog(main_wrapper: WindowControl, patient_name: str) -> None:
    """Handle the encounter dialog that appears after opening an encounter."""

    def find_encounter_dialog_local() -> WindowControl | None:
        desktop = Desktop(backend="uia")
        for i in range(20):
            for w in desktop.windows():
                if w.window_text() == "Patient Encounter Information":
                    print("Encounter dialog found:", w.window_text())
                    return w
            time.sleep(0.5)
            desktop = Desktop(backend="uia")
        print("WARNING: Encounter dialog not found.")
        return None

    encounter_dlg = find_encounter_dialog_local()
    if encounter_dlg:
        notes_field = find_by_auto_id(encounter_dlg, "Edit", "encounter_notes")
        if notes_field is None:
            text_controls = encounter_dlg.descendants(control_type="Text")
            if text_controls:
                notes_field = text_controls[-1]
        if notes_field:
            try:
                notes_field.click_input()
                time.sleep(0.2)
                notes_field.type_keys("Automated test notes: Patient seen for automation testing.")
                print("Added notes to encounter dialog.")
            except Exception as e:
                print(f"Could not add notes to encounter: {e}")
        encounter_buttons = encounter_dlg.descendants(control_type="Button")
        for b in encounter_buttons:
            if b.window_text() in ("OK", "Ok"):
                b.click_input()
                print("Closed encounter dialog.")
                break
        time.sleep(1)


def create_new_appointment(
    main_window: WindowControl,
    patient_table: ControlWrapper,
    activity_log: ControlWrapper,
) -> tuple[str, str, str, str, str, str | None, str | None]:
    """
    Create a new appointment through the UI.
    Returns: (patient_name, date_str, time_str, reason_str, status_str, provider_str, room_str)
    """
    # Click New Appointment button
    new_appt_button = find_button_by_text(main_window, "New Appointment")
    new_appt_button.click_input()
    print("Clicked 'New Appointment' button.")

    dlg = find_new_appointment_dialog(main_window)

    # Find all dialog fields
    fields = find_dialog_fields(dlg)

    # Select combo values
    provider_str, room_str = select_combo_values(fields["provider_combo"], fields["room_combo"])

    # Prepare form values
    patient_name = f"{fake.first_name()}, {fake.last_name()}"
    date_str = datetime.now().strftime("%m/%d/%Y")
    time_str = "11:15 AM"
    reason_str = "Automation test visit"
    status_str = "Scheduled"

    # Fill the appointment form
    fill_appointment_form(fields, patient_name, date_str, time_str, reason_str, status_str, provider_str, room_str)

    # Close dialog
    close_dialog(dlg)

    # Verify appointment was created
    verify_appointment_created(patient_table, patient_name, time_str, status_str, reason_str, room_str)

    return patient_name, date_str, time_str, reason_str, status_str, provider_str, room_str


def open_encounter_for_last_appointment(
    main_window: WindowControl,
    patient_table: ControlWrapper,
    activity_log: ControlWrapper,
    patient_name: str,
) -> None:
    """
    Open encounter dialog for the last appointment in the table.
    """
    # Select last row
    cells = patient_table.children(control_type="DataItem")
    try:
        total_rows = patient_table.iface_table.RowCount
        total_cols = patient_table.iface_table.ColumnCount
    except Exception:
        total_cols = 6
        total_rows = len(cells) // total_cols
    last_row_index = total_rows - 1
    last_row_cells = cells[last_row_index * total_cols: (last_row_index + 1) * total_cols]
    if last_row_cells:
        last_row_cells[0].click_input()
        print("Selected last appointment row.")

    # Click Open Encounter button
    open_enc_button = find_button_by_text(main_window, "Open Encounter")
    open_enc_button.click_input()
    print("Clicked 'Open Encounter' button.")

    # Wait for encounter log entry
    def _log_contains_encounter() -> bool:
        texts = get_all_activity_log_entries(activity_log)
        print("Activity log entries:", texts)
        return any("Encounter opened for" in t and patient_name in t for t in texts)

    print("Waiting for encounter log entry...")
    try:
        timings.wait_until_passes(30, 1.0, _log_contains_encounter)
    except timings.TimeoutError:
        print("WARNING: Encounter log entry not found within timeout.")

    # Handle encounter dialog
    handle_encounter_dialog(main_window, patient_name)


def apply_filters(
    main_wrapper: WindowControl,
    patient_table: ControlWrapper,
    patient_search: ControlWrapper | None,
    patient_name: str | None = None,
    status_str: str | None = None,
    provider_str: str | None = None,
) -> int:
    """
    Apply multiple filters simultaneously (patient, status, provider).
    Returns the number of filtered rows.
    """
    # Clear all filters first
    if patient_search is not None:
        patient_search.set_text("")
        time.sleep(0.2)

    # Find filter combos
    status_filter_combo = find_by_auto_id(main_wrapper, "ComboBox", "filter_status_combo")
    if status_filter_combo is None:
        filter_combos = main_wrapper.descendants(control_type="ComboBox")
        if len(filter_combos) > 2:
            status_filter_combo = filter_combos[-1]

    provider_filter_combo = find_by_auto_id(main_wrapper, "ComboBox", "filter_resource_combo")
    if provider_filter_combo is None:
        filter_combos = main_wrapper.descendants(control_type="ComboBox")
        if filter_combos:
            provider_filter_combo = filter_combos[0]

    # Reset combo filters
    if status_filter_combo:
        try:
            status_filter_combo.select("All Statuses")
            time.sleep(0.2)
        except Exception:
            pass

    if provider_filter_combo:
        try:
            provider_filter_combo.select("All Providers")
            time.sleep(0.2)
        except Exception:
            pass

    # Apply patient filter
    if patient_search is not None and patient_name:
        patient_search.set_text(patient_name.split(",")[0])
        print(f"Applied patient filter: {patient_name.split(',')[0]}")
        time.sleep(0.3)

    # Apply status filter
    if status_filter_combo and status_str:
        try:
            status_filter_combo.select(status_str)
            print(f"Applied status filter: {status_str}")
            time.sleep(0.3)
        except Exception as e:
            print(f"Could not apply status filter: {e}")

    # Apply provider filter
    if provider_filter_combo and provider_str:
        try:
            provider_filter_combo.select(provider_str)
            print(f"Applied provider filter: {provider_str}")
            time.sleep(0.3)
        except Exception as e:
            print(f"Could not apply provider filter: {e}")

    # Wait for filters to apply
    time.sleep(0.5)

    # Count filtered rows
    try:
        cells = patient_table.children(control_type="DataItem")
        filtered_rows = len(cells) // 6
        print(f"Filtered rows: {filtered_rows}")
        return filtered_rows
    except Exception:
        return 0


def clear_filters(
    main_wrapper: WindowControl,
    patient_search: ControlWrapper | None,
) -> None:
    """Clear all filters (reset to show all appointments)."""
    print("Clearing all filters...")

    # Clear patient search
    if patient_search is not None:
        patient_search.set_text("")
        time.sleep(0.2)

    # Reset status filter
    status_filter_combo = find_by_auto_id(main_wrapper, "ComboBox", "filter_status_combo")
    if status_filter_combo is None:
        filter_combos = main_wrapper.descendants(control_type="ComboBox")
        if len(filter_combos) > 2:
            status_filter_combo = filter_combos[-1]

    if status_filter_combo:
        try:
            status_filter_combo.select("All Statuses")
            time.sleep(0.2)
        except Exception:
            pass

    # Reset provider filter
    provider_filter_combo = find_by_auto_id(main_wrapper, "ComboBox", "filter_resource_combo")
    if provider_filter_combo is None:
        filter_combos = main_wrapper.descendants(control_type="ComboBox")
        if filter_combos:
            provider_filter_combo = filter_combos[0]

    if provider_filter_combo:
        try:
            provider_filter_combo.select("All Providers")
            time.sleep(0.2)
        except Exception:
            pass

    print("All filters cleared.")


def test_filters(
    main_wrapper: WindowControl,
    patient_table: ControlWrapper,
    patient_search: ControlWrapper | None,
    patient_name: str,
    status_str: str,
    provider_str: str | None,
) -> None:
    """Test the filtering functionality."""
    print("\n=== Testing Filters ===")

    # Test individual filters
    if patient_search is not None:
        patient_search.set_text("")
        time.sleep(0.3)
        patient_search.set_text(patient_name.split(",")[0])
        print(f"Filtered by patient name: {patient_name.split(',')[0]}")
        time.sleep(1)
        cells = patient_table.children(control_type="DataItem")
        filtered_rows = len(cells) // 6
        print(f"Rows after patient filter: {filtered_rows}")
        patient_search.set_text("")
        time.sleep(0.5)

    status_filter_combo = find_by_auto_id(main_wrapper, "ComboBox", "filter_status_combo")
    if status_filter_combo is None:
        filter_combos = main_wrapper.descendants(control_type="ComboBox")
        if len(filter_combos) > 2:
            status_filter_combo = filter_combos[-1]

    if status_filter_combo:
        try:
            status_filter_combo.select(status_str)
            print(f"Filtered by status: {status_str}")
            time.sleep(1)
            cells = patient_table.children(control_type="DataItem")
            filtered_rows = len(cells) // 6
            print(f"Rows after status filter: {filtered_rows}")
            status_filter_combo.select("All Statuses")
            time.sleep(0.5)
        except Exception as e:
            print(f"Could not test status filter: {e}")

    provider_filter_combo = find_by_auto_id(main_wrapper, "ComboBox", "filter_resource_combo")
    if provider_filter_combo is None:
        filter_combos = main_wrapper.descendants(control_type="ComboBox")
        if filter_combos:
            provider_filter_combo = filter_combos[0]

    if provider_filter_combo and provider_str:
        try:
            provider_filter_combo.select(provider_str)
            print(f"Filtered by provider: {provider_str}")
            time.sleep(1)
            cells = patient_table.children(control_type="DataItem")
            filtered_rows = len(cells) // 6
            print(f"Rows after provider filter: {filtered_rows}")
            provider_filter_combo.select("All Providers")
            time.sleep(0.5)
        except Exception as e:
            print(f"Could not test provider filter: {e}")

    # Test combined filters
    print("\n=== Testing Combined Filters ===")
    
    # Test patient + status
    print("Testing: Patient + Status")
    apply_filters(main_wrapper, patient_table, patient_search, patient_name, status_str, None)
    time.sleep(1)
    clear_filters(main_wrapper, patient_search)
    time.sleep(0.5)

    # Test patient + provider
    if provider_str:
        print("Testing: Patient + Provider")
        apply_filters(main_wrapper, patient_table, patient_search, patient_name, None, provider_str)
        time.sleep(1)
        clear_filters(main_wrapper, patient_search)
        time.sleep(0.5)

    # Test all three filters combined
    if provider_str:
        print("Testing: Patient + Status + Provider")
        apply_filters(main_wrapper, patient_table, patient_search, patient_name, status_str, provider_str)
        time.sleep(1)
        clear_filters(main_wrapper, patient_search)
        time.sleep(0.5)


def close_dialog(dlg: WindowControl) -> None:
    """Close the dialog by clicking OK."""
    dlg_buttons = dlg.descendants(control_type="Button")
    print("Dialog buttons:", [b.window_text() for b in dlg_buttons])
    ok_clicked = False
    for label in ("OK", "Ok", "Salvar", "Save"):
        for b in dlg_buttons:
            if b.window_text() == label:
                b.click_input()
                print(f"Clicked '{label}' on dialog.")
                ok_clicked = True
                break
        if ok_clicked:
            break
    if dlg.is_visible():
        if dlg_buttons:
            dlg_buttons[0].click_input()
            print("Clicked OK button again to close dialog.")
    if not ok_clicked:
        if dlg_buttons:
            dlg_buttons[0].click_input()
            print("Clicked first dialog button as fallback.")
        else:
            print("WARNING: No buttons found on dialog.")
    try:
        for i in range(20):
            if not dlg.is_visible():
                print("Dialog is no longer visible.")
                break
            time.sleep(0.5)
    except Exception:
        pass


def main() -> None:
    _, main_window = get_or_launch_app()
    print("Using backend:", main_window.backend.name)

    # Discover key controls
    controls = discover_main_window_controls(main_window)
    activity_log = controls["activity_log"]
    patient_table = controls["patient_table"]
    patient_search = controls["patient_search"]

    # Create new appointment
    patient_name, date_str, time_str, reason_str, status_str, provider_str, room_str = create_new_appointment(
        main_window, patient_table, activity_log
    )

    # Optional: test patient search
    apply_filters(main_window, patient_table, patient_search, patient_name, status_str, provider_str)

    # Open encounter for last appointment
    open_encounter_for_last_appointment(main_window, patient_table, activity_log, patient_name)

    # Test filters
    test_filters(main_window, patient_table, patient_search, patient_name, status_str, provider_str)

    # Extract and display all activity log entries
    print("\n=== All Activity Log Entries ===")
    all_log_entries = get_all_activity_log_entries(activity_log)
    for i, entry in enumerate(all_log_entries, 1):
        print(f"{i}. {entry}")
    print(f"\nTotal log entries: {len(all_log_entries)}")

    print("\nDone. Leaving main window open so you can inspect it.")


if __name__ == "__main__":
    main()
