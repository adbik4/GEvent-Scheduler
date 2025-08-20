"""
==================================================
 File:          flyby_ops.py
 Author:        Adrian Bik
 Email:         adrian.mbik@gmail.com
 Website:       https://github.com/adbik4/GEvent-Scheduler
 Institution:   AGH University of Science and Technology
                SatLab
 Created:       19.02.2025

 Description:   
 Contains the Flyby class and related computations.
==================================================
"""

import ephem
import requests
from math import pi
from time import sleep
from datetime import datetime, timedelta

class Flyby:
  # defaults
  def __init__(self, rise_time=datetime(2004, 7, 12, 4, 20), set_time=datetime(2004, 7, 12, 21, 37), max_alt=0):
    self.rise_time = rise_time
    self.set_time = set_time
    self.max_alt = max_alt
    self.array_idx = None
  
  def isBest(self, flyby_array):
      n = len(flyby_array)
      if n == 1:                        # lista jest jednoelementowa
        return True
      elif self.array_idx == 0:         # pierwszy element listy
        last_flyby = Flyby(max_alt=-5)  # coś ujemnego
        next_flyby = flyby_array[self.array_idx + 1]
      elif self.array_idx == n-1:       # ostatni element listy
        next_flyby = Flyby(max_alt=-5)  # coś ujemnego
        last_flyby = flyby_array[self.array_idx - 1]
      else:                             # normalny element listy
        last_flyby = flyby_array[self.array_idx - 1]
        next_flyby = flyby_array[self.array_idx + 1]

      # accentuate the best flyby
      delta1 = self.max_alt - last_flyby.max_alt
      delta2 = next_flyby.max_alt - self.max_alt
      if delta1 > 0 and delta2 < 0:
        return True
      else:
        return False

def print_array(arr):
  for line in arr:
    print(line)

def rad_to_deg(angle):
   return angle * 180 / pi

def deg_to_rad(angle):
   return angle * pi / 180      
      
def get_flybys(setup, start_time, end_time):
  # Observer's location
  observer = ephem.Observer()
  observer.lat = deg_to_rad(50.065804432089784)
  observer.lon = deg_to_rad(19.918054743801537)
  observer.elevation = 220

  api_url = "https://api.tinygs.com/v1/satellite/" + setup.target

  print("Getting the satellites current position...")
  if setup.tle_from_file:
    # load tle from file
    print("loading TLE from file")
    f = open(f"tle/{setup.tle_filename}.tle", "r")
    tle = []
    for line in f:
      tle.append(line[:-1])
  else:
    try:
        response = requests.get(api_url, timeout=5)
        sat_metadata = response.json()
        tle = sat_metadata["tle"]
        print("Satellite info updated successfully")

        # write tle to file as backup
        with open("tle/last_tle.tle", "w") as f:
          for line in tle:
            f.write(line + "\n")

    except Exception as error:
        print(f"API request FAILED: {error}")
        print("USING RECENT BACKUP")

        # load tle from backup
        with open("tle/last_tle.tle", "r") as f:
          tle = []
          for line in f:
            tle.append(line[:-1])

  f.close()
  print_array(tle)
  print("---------------------------------------------------------------------")

  # Create satellite object
  satellite = ephem.readtle(*tle)

  # Calculate flybys
  current_time = start_time
  flyby_array = []

  while current_time < end_time:
      observer.date = ephem.Date(current_time)
      next_pass = observer.next_pass(satellite, singlepass=True)

      flyby = Flyby()
      flyby.rise_time = ephem.localtime(next_pass[0])
      flyby.set_time = ephem.localtime(next_pass[4])
      flyby.max_alt = rad_to_deg(next_pass[3])  # Maximum altitude during the pass

      if flyby.max_alt > setup.elevation_thresh:  # Satellite is visible if above the horizon
          flyby_array.append(flyby)
      
      current_time = ephem.localtime(next_pass[4]) + timedelta(seconds=1)  # Move to after the next pass
  return flyby_array