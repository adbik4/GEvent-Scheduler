"""
==================================================
 File:          main.py
 Author:        Adrian Bik
 Email:         adrian.mbik@gmail.com
 Website:       https://github.com/adbik4/GEvent-Scheduler
 Institution:   AGH University of Science and Technology
                SatLab
 Created:       17.01.2025

 Description:   
 This is the main structure and entry point that initializes the setup, fetches flybys, and updates the calendar
 One update cycle should take around 2 minutes. The speed is bottlenecked by Google's API
 
 The properties and look of an event are described in event.py
==================================================
"""

from time import sleep
from datetime import datetime, timedelta

from google_api import *
from utils import Setup
from flyby_ops import get_flybys

setup = Setup( dont_push = False,           # to calendar (this setting exists for testing purposes)
                target = "HYPE",            # only for getting the tle from tinyGS
                tle_from_file = False,      # True: from file ;  False: live from tinyGS
                tle_filename = "SAT88384",  # without .tle
                elevation_thresh = 5,       # degrees
                calendar_id = "91c6a4a2f8614e356e7df1b8bce753a6d74c99828af63e09cfc66f022333a6f2@group.calendar.google.com",
                sheets_id = "1r3gXeT1ZgJhLqL86hPMUdS2J1waxQgAtk_ya6BqWVxY" )

def main():
  services = init_api() # two services in one {"calendar", "sheets"}

  # find out what's the last event in the calendar so far
  final_event_time = calendar_tail(services["calendar"], setup)
  if final_event_time == None:
    # the program got turned off and it has to catch up again
    flyby_array = get_flybys(setup, start_time=datetime.now(), end_time=datetime.now()+timedelta(days=7))  # calculate another week
    update_calendar(services, setup, flyby_array)
    final_event_time = calendar_tail(services["calendar"], setup)  # refresh last event
  
  while True:
    # UPDATE THE CALENDAR
    curr_time = datetime.now()
    flyby_array = get_flybys(setup, start_time=curr_time, end_time=final_event_time)   # calculate from now to the last event in the calendar
    update_calendar(services, setup, flyby_array)  # update existing entries
    if (final_event_time - curr_time) < timedelta(days=7):
      # there's less than a week of events left
      # EXTEND THE CALENDAR
      flyby_array = get_flybys(setup, start_time=final_event_time, end_time=final_event_time+timedelta(days=7)) # calculate from the last event in the calendar to an additional week
      update_calendar(services, setup, flyby_array)
      final_event_time = calendar_tail(services["calendar"], setup)  # refresh last event
    
    print("Finished! Starting next cycle in an hour")
    sleep(3600) # sleep one hour

if __name__ == "__main__":
  main()