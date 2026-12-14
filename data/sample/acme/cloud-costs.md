# Acme cloud cost rules

Every AWS account at Acme must have a monthly budget alert configured, sent to the owning team and to the FinOps channel. Accounts without an alert are flagged in the weekly cost report.

## Tagging

All resources must have the tags team, environment and cost-center. Untagged resources are reported every Monday and deleted after 30 days if nobody claims them, except in production.

## Development environments

Development and staging environments must be shut down outside working hours using the scheduler. GPU instances in development are limited to 8 hours per day per engineer.

## Large purchases

Savings Plans and Reserved Instances are bought only by the FinOps team, once per quarter, based on the last 90 days of usage.

## AI and LLM usage

Calls to external LLM APIs must go through the internal gateway, which records the team, the model and the number of tokens. Each team has a monthly token budget; going over it blocks new requests until a manager approves more budget.
