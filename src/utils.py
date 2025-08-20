"""
==================================================
 File:          utils.py
 Author:        Adrian Bik
 Email:         adrian.mbik@gmail.com
 Website:       https://github.com/adbik4/GEvent-Scheduler
 Institution:   AGH University of Science and Technology
                SatLab
 Created:       17.01.2025

 Description:   
 Contains all of the utilities required for the functionality of HYPE_flybys.py
==================================================
"""

from datetime import datetime

class Setup:
   def __init__(self, dont_push = False, update_day=None, target=None, tle_from_file=False, tle_filename=None, initial_date=None, end_date=None, elevation_thresh=10, calendar_id=None, sheets_id = None):
    self.dont_push = dont_push
    self.update_day = update_day
    self.target = target
    self.tle_from_file = tle_from_file
    self.tle_filename = tle_filename
    self.elevation_thresh = elevation_thresh  # degrees
    self.calendar_id = calendar_id
    self.sheets_id = sheets_id

def date2googledate(date):
  return (date - datetime(1899, 12, 30)).days

def json_t_formatter(t):
    return f"{t.year}-{t.month:02}-{t.day:02}T{t.hour:02}:{t.minute:02}:{t.second:02}+01:00"

def h_readable_dtime(time):
  minutes = int((time.total_seconds() // 60))
  seconds = round((time.total_seconds() % 60))
  return f"{minutes:02} minut {seconds:02} sekund"

def h_readable_time(time):
  return f"{time.hour:02}:{time.minute:02}"

def h_readable_date(time):
  return f"{time.day}.{time.month}.{time.year} {time.hour:02}:{time.minute:02}"
