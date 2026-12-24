# Repair bench
The ticket page lists ticket_actions using the installed settings.json.
Resolve is the only control for closing an open repair and calls resolve on the server.
A technician can close assigned repairs. Leads can close any repair.
Other technicians and observers can view a repair but cannot close it.
The server supplies the signed-in user and the current ticket.
