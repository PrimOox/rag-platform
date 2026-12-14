# Acme deployment process

All production deploys go through the CI/CD pipeline. Manual changes in production are forbidden, except during an incident with an open incident ticket.

## Deploy windows

Deploys are allowed Monday to Thursday, 09:00 to 16:00 US Eastern time. Deploys on Friday need approval from the on-call engineering manager.

## Deploy freeze

Production deploys are frozen from December 20 to January 5. During the freeze only fixes for incidents of severity 1 or 2 can be deployed, and each one needs approval from a director and a rollback plan written in the ticket.

## Rollback

Every deploy must be reversible in less than 15 minutes. Database migrations must be backwards compatible with the previous version of the application, so the code can be rolled back without restoring the database.

## Approvals

A pull request needs one approval from a code owner. Changes to infrastructure code (Terraform) need two approvals, one of them from the platform team.
