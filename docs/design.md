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
Holds raw data from the helpdesk, add reference file column and timestamp of when data was loaded. Bronze is strictly append-only, with fields stored as strings.
### Silver
Holds validated and clean data from bronze, never directly from source files. Silver layer will deduplicate events and keep both current state and full history of each ticket.
### Gold
Holds data specifically modeled for reporting. Specifically we will be creating tables to view ticket resolution time, SLA breaches, workload by team, and ticket volume by requester department to see which areas of the business need the most support. Reporting is by department rather than by individual, so no personal data is needed in gold.

## Sensitive data
The main piece of sensitive data is the email address tied to the requesters files, this data will be kept out of the gold layer to prevent business users from being able to access that data. Bronze will only be accessed by the Data Engineering team who all have access to view sensitive data. For the silver layer we will use column masks to prevent those who are not allowed to see the sensitive data.
