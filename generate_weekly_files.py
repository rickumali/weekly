from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict
import re

def get_monday_of_week(date):
    """Get the Monday of the week for a given date."""
    # weekday() returns 0 for Monday, 6 for Sunday
    days_since_monday = date.weekday()
    monday = date - timedelta(days=days_since_monday)
    return monday

def parse_date_from_line(line):
    """Extract YYYYMMDD from the line prefix."""
    match = re.match(r'(\d{8})\.txt:', line)
    if match:
        date_str = match.group(1)
        try:
            return datetime.strptime(date_str, '%Y%m%d')
        except ValueError:
            return None
    return None

def group_lines_by_week(input_file):
    """Read input file and group lines by their Monday."""
    weekly_data = defaultdict(list)
    
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            date = parse_date_from_line(line)
            
            if date:
                monday = get_monday_of_week(date)
                monday_str = monday.strftime('%Y%m%d')
                weekly_data[monday_str].append(line)
            else:
                # Handle lines that don't match the expected format
                print(f"Warning: Could not parse date from line: {line[:50]}...")
    
    return weekly_data

def create_weekly_files(weekly_data, output_dir='.'):
    """Create weekly-YYYYMMDD.txt files with grouped content."""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    for monday_str, lines in sorted(weekly_data.items()):
        filename = output_path / f'weekly-{monday_str}.txt'
        
        with open(filename, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f'Week of {monday_str}\n')
            f.write('=' * 40 + '\n\n')
            
            # Write all lines for this week
            for line in lines:
                f.write(line + '\n')
        
        print(f"Created {filename} with {len(lines)} lines")

def main(input_file, output_dir='.'):
    """Main function to process input and create weekly files."""
    print(f"Processing {input_file}...")
    
    weekly_data = group_lines_by_week(input_file)
    
    if not weekly_data:
        print("No valid date-prefixed lines found in input file.")
        return
    
    print(f"\nFound {len(weekly_data)} weeks of data")
    create_weekly_files(weekly_data, output_dir)
    print("\nDone!")

import argparse

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Group dated lines into weekly files')
    parser.add_argument('input_file', help='Input file with YYYYMMDD.txt: prefixed lines')
    parser.add_argument('-o', '--output-dir', default='.', 
                       help='Output directory for weekly files (default: current directory)')
    
    args = parser.parse_args()
    main(args.input_file, args.output_dir)
