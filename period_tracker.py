import numpy as np
from dateutil import parser
from dateutil.parser import ParserError
from dateutil.relativedelta import relativedelta
from prettytable import PrettyTable
from pathlib import Path
from datetime import datetime
import re


# Use path cs bf said so
def show_last_period_info(filename: Path | None = None):

    if filename is None:
        filename = Path("period_dates.csv")

    # Read the file
    with filename.open() as file:
        lines = file.readlines()

    # Check if the last file has any logged periods in it
    if len(lines) < 2:
        print("\nYou haven`t logged any period dates yet.", end=2 * "\n")
        return

    # Extract the last logged period's start, end, and cycle length
    split = lines[-1].strip().split(",")
    nr_of_elements = len(split)

    if nr_of_elements < 3:

        last_period_start_date, last_period_end_date = [
            element.strip() for element in split
        ]
        print(
            f"Your last period started on {last_period_start_date} and ended on {last_period_end_date}"
        )

    # Print info to user
    else:
        last_period_start_date, last_period_end_date, last_cycle_length = [
            element.strip() for element in split[:3]
        ]
        print(
            f"Your last period started on {last_period_start_date} and ended on {last_period_end_date}",
            f"Your last period lasted {last_cycle_length} days.",
            sep="\n",
            end=2 * "\n",
        )


# Ask the user if they want to view or upload more period data.
def get_period_count() -> int:
    while True:
        # Prompt the user to enter yes or no
        answer = input("\nDo you want to display more dates? (yes/no) ").strip()

        # Check if the input matches yes or no (any capitalization)
        match = re.fullmatch(r"y(es)?|n(o)?", answer, re.IGNORECASE)
        if match:
            break
        else:
            print("\nPlease enter yes or no.", end=2 * "\n")

    answer = match.group()[0]
    if answer == "n":
        return 0

    # Ask the user how many periods they want to display
    while True:
        try:
            number_of_periods_to_output = int(
                input("\nEnter the number of periods to display: ")
            )
        except Exception as e:
            print(f"\033[91mError while attempting int conversion: {e}.\033[97m")
            continue
        return number_of_periods_to_output


def display_more_periods(num_periods_to_output: int, filename: Path | None = None):

    if num_periods_to_output == 0:
        return

    if filename is None:
        filename = Path("period_dates.csv")

    period_table = PrettyTable()

    with filename.open() as file:
        lines = file.readlines()

    data_start_index = max(1, len(lines) - num_periods_to_output)

    for i, line in enumerate(lines):
        split_line = [element.strip() for element in line.split(",")]
        if i == 0:
            period_table.field_names = split_line
        if i >= data_start_index:
            period_table.add_row(split_line)

    print(period_table)


def get_new_period_entry():
    while True:
        # Prompt the user to enter yes or no
        answer = input("\nDo you want to upload more dates? (yes/no) ").strip()

        # Check if the input matches yes or no (any capitalization)
        match = re.fullmatch(r"y(es)?|n(o)?", answer, re.IGNORECASE)
        if match:
            break
        else:
            print("\nPlease enter yes or no.", end=2 * "\n")

    answer = match.group()[0]
    if answer == "n":
        return 0

    # Ask the user how many periods they want to display
    while True:
        try:
            number_of_periods_to_output = int(
                input("\nEnter the number of periods to upload: ")
            )
        except Exception as e:
            print(f"\033[91mError while attempting int conversion: {e}.\033[97m")
            continue
        return number_of_periods_to_output


def add_new_period():
    while True:
        try:
            # Ask the user for the start date
            start_text = input("\nEnter start date: ")
            start_date = parser.parse(start_text, dayfirst=True).date()

            # Ask the user for the end date
            end_text = input("\nEnter end date: ")
            end_date = parser.parse(end_text, dayfirst=True).date()

            # Check if the end date is after the start date
            if end_date > start_date:
                cycle_length = end_date - start_date
                return (
                    start_date.strftime("%d.%m.%Y"),
                    end_date.strftime("%d.%m.%Y"),
                    cycle_length.days,
                )  # valid period, exit function
            else:
                print(
                    "\nEnd date must come after the start date. Please try again.",
                    end=2 * "\n",
                )

        except ParserError:
            # Catch invalid date input and ask again
            print("\nInvalid date format.Please try again.", end=2 * "\n")


#  Append a new period entry to 'period_dates.txt'.
def insert_data(start_date, end_date, cycle_length, filename: Path | None = None):

    if filename is None:
        filename = Path("period_dates.csv")

    # Open file in append mode and write the data
    with filename.open("a") as file:
        file.write(f"{start_date},{end_date},{cycle_length},\n")


def get_period_duration(filename: Path | None = None):

    if filename is None:
        filename = Path("period_dates.csv")

    # Get the data
    period_data = np.genfromtxt(
        filename, delimiter=",", dtype=str, skip_header=1, filling_values=""
    )

    if period_data.ndim == 1:  # handle single row
        period_data = period_data.reshape(1, -1)

    n_rows, n_cols = period_data.shape
    if n_cols < 4:
        empty_col = np.array([""] * n_rows, dtype=object)
        period_data = np.column_stack((period_data, empty_col))

    # Get the period start array
    cycle_start_date = period_data[:, 0]

    # Get the period duration array
    cycle_duration = period_data[:, 3]

    cycle_duration_length = len(cycle_duration)

    # Ensure first row is empty
    if cycle_duration_length > 0:
        cycle_duration[0] = ""

    # Update the values for all empty period duration array
    for i in range(1, cycle_duration_length):
        if cycle_duration[i] == "":
            cycle_duration[i] = str(
                (
                    parser.parse(cycle_start_date[i], dayfirst=True)
                    - parser.parse(cycle_start_date[i - 1], dayfirst=True)
                ).days
            )

    # Put updated column back
    period_data[:, 3] = cycle_duration

    # Save back to CSV, keeping header
    header = "Start date, End date, Cycle length, Cycle duration"
    np.savetxt(
        filename, period_data, delimiter=",", fmt="%s", header=header, comments=""
    )

    return cycle_duration


def weighted_avg_coefficient(cols, filename: Path | None = None):

    if filename is None:
        filename = Path("period_dates.csv")

    # Extract the column containing the cycle lengths
    cycle_durations = np.genfromtxt(
        "period_dates.csv",
        delimiter=",",
        usecols=cols,
        skip_header=1,
        dtype=float,
        filling_values=np.nan,
    )

    mask = ~np.isnan(cycle_durations)
    cycle_durations = cycle_durations[mask]

    # The length of the cyles array
    n_total_cycles = len(cycle_durations)

    # Filter the number of values we want to consider
    MAX_CYCLE_COUNT = 10

    n_recent_cycles = np.clip(n_total_cycles, None, MAX_CYCLE_COUNT)
    cycles_to_be_used = cycle_durations[-n_recent_cycles:]

    # Check if data is not enough
    if len(cycles_to_be_used) == 0:
        return 0.0, 0.0

    # Add a checkpoint so program doesn`t crush when there are not enough values to calculate std`
    if len(cycles_to_be_used) < 2:
        return np.mean(cycles_to_be_used), 0.0

    # Calculate the mean value of the recent cycles
    recent_average = np.mean(cycles_to_be_used)

    # Calculate the std of the recent cycles (Bessel corrected since the recent values are calculated based on the data)
    recent_std = np.std(cycles_to_be_used, ddof=1)

    # Prevent zero/Nan std
    if recent_std == 0 or np.isnan(recent_std):
        recent_std = 1e-6

    # Compute the recency weights
    # The decay constant (rec values = 0.2 - 0.4)
    DECAY_CONSTANT = 0.3
    f_recent = [
        np.exp(-DECAY_CONSTANT * (n_total_cycles - cycle))
        for cycle in range(n_total_cycles)
    ]

    # Compute the data-driven weights
    f_data = []
    for cycle_duration in cycle_durations:
        f_data.append(1 / (1 + (abs(cycle_duration - recent_average)) / recent_std))

    f_recent = np.array(f_recent, dtype=float)
    f_data = np.array(f_data, dtype=float)
    # Normalize the total weights
    weight = f_recent * f_data

    # Fix to provide Uniform dist of weights if we have bad weight cases(Nan, 0)
    if np.sum(weight) == 0 or np.isnan(np.sum(weight)):
        weight = np.ones_like(weight) / len(weight)
    else:
        weight = weight / np.sum(weight)

    # Compute predicted cycle length
    cycle_length = np.sum(weight * cycle_durations)

    # Compute predicted cycle std
    cycle_length_variance = np.sum(weight * (cycle_durations - cycle_length) ** 2)
    cycle_length_std = np.sqrt(cycle_length_variance)

    # Return the values
    return cycle_length, cycle_length_std


def print_period_length_avg(cycle_length, cycle_length_std):
    if np.isnan(cycle_length):
        print(
            "\nCycle length cannot be calculated due to lack of period entries.",
            end=2 * "\n",
        )
    else:
        print(
            f"\nYour period lasts {round(cycle_length)} ± {round(cycle_length_std)} days on average.",
            end=2 * "\n",
        )


def next_cycle_start_prediction(cycle_length, cycle_length_std, filename: Path | None = None):

    if filename is None:
        filename = Path("period_dates.csv")

    # Read the file
    with filename.open() as file:
        lines = file.readlines()

    # Get the data on the last cycle
    last_cycle = lines[-1].strip().split(",")
    # Get the last cycle length
    last_period_start_date = last_cycle[0]
    last_start_date = parser.parse(last_period_start_date, dayfirst=True)
    predicted_start_min = last_start_date + relativedelta(
        days=(cycle_length - cycle_length_std)
    )
    predicted_start_max = last_start_date + relativedelta(
        days=(cycle_length + cycle_length_std)
    )

    next_period_date = last_start_date + relativedelta(days=round(cycle_length))
    days_til_next_period = relativedelta(next_period_date, datetime.now()).days
    print(
        f"\nYour next period is in {days_til_next_period} days "
        f"(likely between {predicted_start_min.strftime("%d.%m.%Y")} and {predicted_start_max.strftime("%d.%m.%Y")}).",
        end=2 * "\n",
    )


def main():
    show_last_period_info()
    display_more_periods(get_period_count())
    for period_entry in range(get_new_period_entry()):
        start_date, end_date, cycle_length = add_new_period()
        insert_data(start_date, end_date, cycle_length)
    get_period_duration()
    print_period_length_avg(*weighted_avg_coefficient(2))
    next_cycle_start_prediction(*weighted_avg_coefficient(3))


if __name__ == "__main__":
    main()
