"""
==================================================
 File:          event.py
 Author:        Adrian Bik
 Email:         adrian.mbik@gmail.com
 Website:       https://github.com/adbik4/GEvent-Scheduler
 Institution:   AGH University of Science and Technology
                SatLab
 Created:       19.02.2025

 Description:   
 Contains the Event class and methods for working with calendar events.
==================================================
"""

import pandas as pd
from datetime import timedelta

from utils import *

class Event:
  def __init__(self, title, desc, date, loc, colorId):
    self.title = title
    self.desc = desc
    self.date = date
    self.loc = loc
    self.colorId = colorId
  
  @classmethod
  def detailed(cls, sheets_service, setup, flyby):
    dream_team = get_people(sheets_service, setup, flyby)
    dtime = flyby.set_time - flyby.rise_time

    title = f"{setup.target} - {flyby.max_alt:.1f}° <<<" #TARGET - max_alt [degrees] <<<
    desc = (f"info na temat przelotu:\n"
            f"- czas trwania: {h_readable_dtime(dtime)}\n"
            f"- max. wys. nad horyzontem: {flyby.max_alt:.1f} stopni\n"
            f"\nobstawienie:\n{dream_team}\n"
            f"zbiórka {h_readable_time(flyby.rise_time - timedelta(minutes=30))}")
    date = (flyby.rise_time, flyby.set_time)
    loc = "AGH D3"
    colorId = "3" # dark purple
    return cls(title, desc, date, loc, colorId)
  
  @classmethod
  def simple(cls, setup, flyby):
    dtime = flyby.set_time - flyby.rise_time
    title = f"{setup.target} - {flyby.max_alt:.1f}°" #TARGET - max_alt [degrees]
    desc = (f"info na temat przelotu:\n"
            f"- czas trwania: {h_readable_dtime(dtime)}\n"
            f"- max. wys. nad horyzontem: {flyby.max_alt:.1f} stopni")
    date = (flyby.rise_time, flyby.set_time)
    loc = "AGH D3"
    colorId = "0" # default
    return cls(title, desc, date, loc, colorId)
  
  def convert2json(self):
    json = {
          "summary" : self.title,
          "description" : self.desc,
          "location" : self.loc,
          "start" : {
              "dateTime" : json_t_formatter(self.date[0]),
              "timeZone" : "Europe/Warsaw"
          },
          "end" : {
              "dateTime" : json_t_formatter(self.date[1]),
              "timeZone" : "Europe/Warsaw"
          },
          'organizer': {'email': 'satlab@agh.edu.pl', 'self': True},
          'reminders': {'useDefault': False},
          'colorId' : str(self.colorId)
        }
    return json

  def find(self, service, setup):
    '''
    Tries to find an event exactly like this in the calendar
    This should work, unless someone manually creates two events with the same timestamp with "HYPE " in its title, location or description using HYPEbots account
    '''
    event_list = service.events().list(calendarId=setup.calendar_id, q=self.title).execute() # get the event list while applying an initial title filter

    # narrow down using the date and creator
    for event in event_list["items"]:
      if event["creator"]["email"] == "hypebot314@gmail.com":
        start_date = event["start"]["dateTime"]
        if start_date == json_t_formatter(self.date[0]):
          return event["id"]
    return None


def get_people(service, setup, flyby):
  # Call the Sheets API
  sheet = service.spreadsheets()
  datarange = (
          sheet.values()
          .get(spreadsheetId=setup.sheets_id,
              range="Obstawienie!B2:ZZ100", # margines dla 100 osób, i na 338 dni (prawie 2x długość misji) więc powinno być ok
              valueRenderOption='UNFORMATTED_VALUE')
          .execute()
      )

  if not datarange:
    print("The spreadsheet could not be found.")
    return
  
  raw_data = datarange.get("values", [])

  # format values using pandas
  data = pd.DataFrame(raw_data)
  df_replace = data.replace([''], [None])
  roles = df_replace.values.tolist()

  column = find_date_column(flyby.rise_time, roles[0])
  if column == None:
    return "  na razie nikt\n"

  team = ""
  for i in range(2, len(roles)):
    person = roles[i]
    if person[column] != None:
      team += f"- {person[0]} @ {person[column]}\n"
  
  if team == "":
    return "  na razie nikt\n"
  else:
    return team

def find_date_column(date, row):
  date_idx = 1
  test_val = int(row[1])
  found = False

  while date_idx < len(row)-1:
    test_val = int(row[date_idx])
    if test_val == date2googledate(date):
      found = True
      break
    date_idx += 2

  if not found:
    return None

  if date.hour < 16:
    # rano
    column = date_idx
  else:
    # wieczór
    column = date_idx + 1
  return column