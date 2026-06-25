# utils.py

import json
import csv
import os


# -----------------------------------------
# CREATE OUTPUT DIRECTORIES
# -----------------------------------------

def create_directories(project_root):

    folders = [
        os.path.join(project_root, "outputs"),
        os.path.join(project_root, "docs"),
        os.path.join(project_root, "docs", "screenshots")
    ]

    for folder in folders:

        if not os.path.exists(folder):
            os.makedirs(folder)


# -----------------------------------------
# LOAD JSON DATA
# -----------------------------------------

def load_json(filepath):

    with open(
            filepath,
            "r",
            encoding="utf-8") as file:

        return json.load(file)


# -----------------------------------------
# SAVE FINAL SCHEDULE TO CSV
# -----------------------------------------

def save_schedule_csv(
        schedule,
        project_root,
        filename="final_schedule.csv"):

    filepath = os.path.join(project_root, "outputs", filename)

    with open(
            filepath,
            "w",
            newline="",
            encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Class",
            "Timeslot",
            "Room",
            "Students",
            "Capacity",
            "Waste"
        ])

        for class_id, info in schedule.items():

            writer.writerow([
                class_id,
                info.get("timeslot", ""),
                info.get("room", ""),
                info.get("students", ""),
                info.get("capacity", ""),
                info.get("waste", "")
            ])

    print(
        f"\nSchedule saved to: {filepath}"
    )


# -----------------------------------------
# SAVE CONFLICT REPORT
# -----------------------------------------

def save_conflict_report(
        unscheduled,
        project_root,
        filename="conflict_report.txt"):

    filepath = os.path.join(project_root, "outputs", filename)

    with open(
            filepath,
            "w",
            encoding="utf-8") as file:

        file.write(
            "===== CONFLICT REPORT =====\n\n"
        )

        if not unscheduled:

            file.write(
                "No unscheduled classes.\n"
            )

        else:

            for item in unscheduled:

                file.write(

                    f"Unscheduled: "
                    f"{item['class']}\n"

                    f"Reason: "
                    f"{item['reason']}\n\n"
                )

    print(
        f"Conflict report saved to: "
        f"{filepath}"
    )


# -----------------------------------------
# TOTAL WASTED SEATS
# -----------------------------------------

def calculate_total_waste(schedule):

    total = 0

    for _, info in schedule.items():

        total += info.get(
            "waste",
            0
        )

    return total


# -----------------------------------------
# PRINT FINAL SCHEDULE
# -----------------------------------------

def print_schedule(schedule):

    print(
        "\n===== FINAL SCHEDULE =====\n"
    )

    for class_id, info in schedule.items():

        print(

            f"{class_id:<10}"

            f"{info.get('timeslot', ''):<8}"

            f"{info.get('room', ''):<8}"

            f"Students="
            f"{info.get('students', ''):<4}"

            f" Capacity="
            f"{info.get('capacity', ''):<4}"

            f" Waste="
            f"{info.get('waste', '')}"
        )


# -----------------------------------------
# PRINT UNSCHEDULED CLASSES
# -----------------------------------------

def print_unscheduled(
        unscheduled):

    print(
        "\n===== UNSCHEDULED =====\n"
    )

    if not unscheduled:

        print(
            "All classes scheduled."
        )

        return

    for item in unscheduled:

        print(

            f"{item['class']}"

            f" -> "

            f"{item['reason']}"
        )


# -----------------------------------------
# PRINT SUMMARY
# -----------------------------------------

def print_summary(
        schedule,
        unscheduled):

    scheduled_count = len(schedule)

    unscheduled_count = len(
        unscheduled
    )

    total_waste = (
        calculate_total_waste(
            schedule
        )
    )

    print(
        "\n===== SUMMARY =====\n"
    )

    print(
        f"Scheduled Classes: "
        f"{scheduled_count}"
    )

    print(
        f"Unscheduled Classes: "
        f"{unscheduled_count}"
    )

    print(
        f"Total Wasted Seats: "
        f"{total_waste}"
    )


# -----------------------------------------
# EXPORT SIMPLE TEXT REPORT
# -----------------------------------------

def save_summary_report(
        schedule,
        unscheduled,
        project_root,
        filename="summary_report.txt"):

    filepath = os.path.join(project_root, "outputs", filename)

    total_waste = (
        calculate_total_waste(
            schedule
        )
    )

    with open(
            filepath,
            "w",
            encoding="utf-8") as file:

        file.write(
            "CAMPUS PUZZLE "
            "SCHEDULING REPORT\n\n"
        )

        file.write(
            f"Scheduled Classes: "
            f"{len(schedule)}\n"
        )

        file.write(
            f"Unscheduled Classes: "
            f"{len(unscheduled)}\n"
        )

        file.write(
            f"Total Wasted Seats: "
            f"{total_waste}\n\n"
        )

        file.write(
            "UNSCHEDULED CLASSES\n"
        )

        file.write(
            "-------------------\n"
        )

        if not unscheduled:

            file.write(
                "None\n"
            )

        else:

            for item in unscheduled:

                file.write(

                    f"{item['class']}"

                    f" - "

                    f"{item['reason']}\n"
                )

    print(
        f"Summary report saved to: "
        f"{filepath}"
    )