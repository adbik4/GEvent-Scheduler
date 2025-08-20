"""
==================================================
 File:          google_api.py
 Author:        Adrian Bik
 Email:         adrian.mbik@gmail.com
 Website:       https://github.com/adbik4/GEvent-Scheduler
 Institution:   AGH University of Science and Technology
                SatLab
 Created:       19.02.2025

 Description:   
 Handles authentication and interaction with Google services.
==================================================
"""

import os
import json
from datetime import datetime, time
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from event import Event
from utils import h_readable_time, h_readable_date

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar', 'https://www.googleapis.com/auth/spreadsheets.readonly']

def init_api():
  creds = None
  # The file token.json stores the user's access and refresh tokens, and is
  # created automatically when the authorization flow completes for the first
  # time.

  # Read credentials from environment variable
  token_filepath = os.environ.get("GOOGLE_TOKEN", "/run/secrets/google_token")

  if token_filepath != None:
    creds = Credentials.from_authorized_user_file(token_filepath, SCOPES)
  else:
    raise FileNotFoundError(f"Token file not found at {token_filepath}")

  try:
    calendar_service = build("calendar", "v3", credentials=creds)
    sheets_service = build("sheets", "v4", credentials=creds)
  except HttpError as error:
    print(f"An error occurred: {error}")

  return {"calendar" : calendar_service, "sheets" : sheets_service}

def calendar_tail(service, setup):
  try:
    # Call the Calendar API
    events_result = (
        service.events()
        .list(
            calendarId=setup.calendar_id,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )
    events = events_result.get("items", [])

    if not events:
      print("No upcoming events found.")
      return None # the program should run the "add next week" procedures

    tail = events[len(events)-1] # get last last event
    date_str = tail["end"].get("dateTime", tail["end"].get("date")) # extract date in string format
    date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M:%S+01:00') # convert to a datetime object
    return date
      
  except HttpError as error:
    print(f"An error occurred: {error}")
    quit()

def delete_events_on_date(service, setup, date):
    """
    Deletes all events on a specified date.
    """
    time_min = datetime.combine(date, time.min).isoformat() + 'Z'
    time_max = datetime.combine(date, time.max).isoformat() + 'Z'

    # Fetch events within the specified time range
    events_result = service.events().list(
        calendarId=setup.calendar_id,
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True
    ).execute()
    
    events = events_result.get('items', [])

    if not events:
        return None   # nothing to do

    # Delete each event
    for event in events:
        event_id = event['id']
        service.events().delete(calendarId=setup.calendar_id, eventId=event_id).execute()
        print(f"Deleted event: '{event.get('summary', 'No Title')}'")

def update_calendar(service, setup, flyby_array):
  '''
  this funtion will add new entries to the calendar if it finds events within the date range from the setup that don't exist yet
  if they do exist however, it will update them
  '''
  last_date = datetime(1970, 1, 1)
  for i in range(len(flyby_array)):
    flyby = flyby_array[i]
    flyby.array_idx = i
    
    if flyby.isBest(flyby_array):
      new_event = Event.detailed(service["sheets"], setup, flyby)
    else:
      new_event = Event.simple(setup, flyby)
    
    if setup.dont_push:
      # CODE FOR DEBUGGING
      existing_id = new_event.find(service["calendar"], setup)
      print("id:", existing_id)
      print(f"[DATE]\n{h_readable_date(new_event.date[0])} - {h_readable_time(new_event.date[1])}\n[TITLE]\n {new_event.title}\n[DESC]\n {new_event.desc}\n")
      return
    
    if flyby.rise_time.day != last_date.day:
      last_date = flyby.rise_time
      delete_events_on_date(service["calendar"], setup, flyby.rise_time)
    
    # put a new event into the calendar
    log_reference = f"{new_event.title} {h_readable_date(new_event.date[0])} - {h_readable_time(new_event.date[1])}"
    
    response = service["calendar"].events().insert(calendarId=setup.calendar_id, body=new_event.convert2json()).execute()  
    if response == None:
      print(f"Couldn't create event '{log_reference}'")
    else:
      print(f"Event '{log_reference}' was created")
