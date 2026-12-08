# Help Desk Pipeline – Design

## Overview
One or two sentences on what this pipeline does and who uses it.

## Sources
| Source    | Format    | Lands in (bronze table)             |
|-----------|-----------|-------------------------------------|
|Tickets    | JSON      | helpdesk_bronze.tickets_events_raw  |
|events     | files     |                                     |
|-----------|-----------|-------------------------------------|
|Teams      | Reference | helpdesk_bronze.teams_raw           |
|           | list      |                                     |
|-----------|-----------|-------------------------------------|      
| Requsters | Reference | helpdesk_bronze.requesters_raw      |
|           | list      |                                     |
|-----------|-----------|-------------------------------------|
## Layers
### Bronze - Holds raw data from the helpdesk, add reference file column and timestamp of when data was loaded.
### Silver - Holds validated and cleam data from bronze, never directly from source files.
### Gold - Holds data specifically modeled for reporting.

## Sensitive data
The main piece of sensitive data is the email address tied to the requesters files, this data will be kept out of the gold layer to prevent business users from being able to access that data.
