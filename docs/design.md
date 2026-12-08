# Help Desk Pipeline – Design

## Overview
This pipeline is being build to load in data from our internal helpdesk tool. We want to provide metrics regarding ticket resolution time and see what teams are working on what issues the most.

## Sources
| Source         | Format          | Lands in (bronze table)             |
|----------------|-----------------|-------------------------------------|
| Tickets events | JSON files      | helpdesk_bronze.tickets_events_raw  |
| Teams          | Reference list  | helpdesk_bronze.teams_raw           |     
| Requsters      | Reference       | helpdesk_bronze.requesters_raw      |


## Layers
### Bronze - Holds raw data from the helpdesk, add reference file column and timestamp of when data was loaded.
### Silver - Holds validated and cleam data from bronze, never directly from source files.
### Gold - Holds data specifically modeled for reporting.

## Sensitive data
The main piece of sensitive data is the email address tied to the requesters files, this data will be kept out of the gold layer to prevent business users from being able to access that data.
