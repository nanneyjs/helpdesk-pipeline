# Help Desk Pipeline – Design

## Overview
This pipeline is being built to load in data from our internal helpdesk tool. We want to provide metrics regarding ticket resolution time and see what teams are working on what issues the most.

## Sources
| Source         | Format          | Lands in (bronze table)             |
|----------------|-----------------|-------------------------------------|
| Ticket events  | JSON files      | helpdesk_bronze.ticket_events_raw   |
| Teams          | Reference list  | helpdesk_bronze.teams_raw           |     
| Requesters     | Reference list  | helpdesk_bronze.requesters_raw      |


## Layers
### Bronze
Holds raw data from the helpdesk, add reference file column and timestamp of when data was loaded. Bronze is strictly appended-only, with fields stored as strings.
### Silver
Holds validated and clean data from bronze, never directly from source files. Silver layer will deduplicate events and keep both current state and full history of each ticket.
### Gold
Holds data specifically modeled for department. Specifically we will be creating tables to view ticket resolution time, workload by team, and reports by requesters to see if there are specific individuals who are putting in more tickets than others.

## Sensitive data
The main piece of sensitive data is the email address tied to the requesters files, this data will be kept out of the gold layer to prevent business users from being able to access that data. Bronze will only be accessed by the Data Engineering team who all have access to view sensitive data. For the silver layer we will use column masks to prevent those who are not allowed to see the sensitive data.
