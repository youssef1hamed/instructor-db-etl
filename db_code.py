"""
Instructor Database ETL Module
-----------------------------
This module handles ETL operations for instructor data,
loading CSV data into SQLite database and performing basic queries.
"""

import sqlite3
import pandas as pd
import os
from pathlib import Path
from typing import Optional, List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class InstructorETL:
    """
    A class to handle ETL operations for instructor data.
    
    Attributes:
        db_path (str): Path to the SQLite database file
        table_name (str): Name of the table to store instructor data
        attribute_list (List[str]): Column names for the instructor table
    """
    
    def __init__(self, db_path: str = 'STAFF.db', table_name: str = 'INSTRUCTOR'):
        """
        Initialize the InstructorETL class.
        
        Args:
            db_path (str): Path to SQLite database file
            table_name (str): Name of the table for instructor data
        """
        self.db_path = db_path
        self.table_name = table_name
        self.attribute_list = ['ID', 'FNAME', 'LNAME', 'CITY', 'CCODE']
        self.conn = None
        
    def connect(self) -> sqlite3.Connection:
        """Establish database connection."""
        try:
            self.conn = sqlite3.connect(self.db_path)
            logger.info(f"Connected to database: {self.db_path}")
            return self.conn
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            raise
            
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
            
    def load_csv_to_db(self, file_path: str, if_exists: str = 'replace') -> None:
        """
        Load CSV data into SQLite database.
        
        Args:
            file_path (str): Path to the CSV file
            if_exists (str): Behavior when table exists ('replace', 'append', 'fail')
        """
        try:
            # Validate file exists
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"CSV file not found: {file_path}")
            
            # Read CSV data
            df = pd.read_csv(file_path, names=self.attribute_list)
            logger.info(f"Loaded {len(df)} records from {file_path}")
            
            # Load to database
            df.to_sql(self.table_name, self.conn, if_exists=if_exists, index=False)
            logger.info(f"Data loaded to table '{self.table_name}'")
            
        except Exception as e:
            logger.error(f"Failed to load CSV to database: {e}")
            raise
            
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute SQL query and return results as DataFrame.
        
        Args:
            query (str): SQL query to execute
            
        Returns:
            pd.DataFrame: Query results
        """
        try:
            logger.info(f"Executing query: {query}")
            result = pd.read_sql(query, self.conn)
            logger.info(f"Query returned {len(result)} rows")
            return result
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise
            
    def get_all_instructors(self) -> pd.DataFrame:
        """Get all instructor records."""
        query = f"SELECT * FROM {self.table_name}"
        return self.execute_query(query)
    
    def get_instructor_names(self) -> pd.DataFrame:
        """Get only first names of instructors."""
        query = f"SELECT FNAME FROM {self.table_name}"
        return self.execute_query(query)
    
    def get_total_count(self) -> int:
        """Get total number of instructor records."""
        query = f"SELECT COUNT(*) as count FROM {self.table_name}"
        result = self.execute_query(query)
        return result['count'].iloc[0]
    
    def append_instructor(self, instructor_data: Dict[str, Any]) -> None:
        """
        Append a new instructor record.
        
        Args:
            instructor_data (Dict[str, Any]): Dictionary containing instructor data
        """
        df = pd.DataFrame([instructor_data])
        df.to_sql(self.table_name, self.conn, if_exists='append', index=False)
        logger.info(f"Appended instructor: {instructor_data}")


def main():
    """Main execution function."""
    # Initialize ETL class
    etl = InstructorETL()
    
    try:
        # Connect to database
        etl.connect()
        
        # Load data from CSV
        file_path = Path(__file__).parent.parent / 'data' / 'INSTRUCTOR.csv'
        etl.load_csv_to_db(str(file_path))
        
        # Perform queries
        print("\n" + "="*50)
        print("ALL INSTRUCTORS:")
        print(etl.get_all_instructors())
        
        print("\n" + "="*50)
        print("INSTRUCTOR FIRST NAMES:")
        print(etl.get_instructor_names())
        
        print("\n" + "="*50)
        print(f"TOTAL INSTRUCTORS: {etl.get_total_count()}")
        
        # Append new instructor
        new_instructor = {
            'ID': 100,
            'FNAME': 'John',
            'LNAME': 'Doe',
            'CITY': 'Paris',
            'CCODE': 'FR'
        }
        etl.append_instructor(new_instructor)
        
        print("\n" + "="*50)
        print(f"TOTAL INSTRUCTORS AFTER APPEND: {etl.get_total_count()}")
        
    except Exception as e:
        logger.error(f"ETL process failed: {e}")
    finally:
        etl.close()


if __name__ == "__main__":
    main()