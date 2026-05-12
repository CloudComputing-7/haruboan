# HaruBoan AWS Architecture Diagram Brief

## Purpose

This document is for another agent or designer to create an AWS architecture diagram for the HaruBoan service.

The diagram should explain how crawled security data flows through tagging, LLM report generation, storage, and email delivery.

## Service Summary

HaruBoan is a security newsletter/report service.

The pipeline is:

1. Crawl security issues from sources such as KISA and RSS.
2. Tag each issue for the most suitable user audience.
3. Generate a report with an LLM based on the selected audience.
4. Store raw issues, tagging results, and final reports.
5. Send reports to subscribers by email.

## Audience For This Diagram

- Internal engineering discussion
- Architecture review
- Future implementation planning

This is not a marketing diagram. It should be clear, practical, and implementation-oriented.

## Recommended AWS Services

Use these services in the main diagram:

- Amazon EventBridge Scheduler
- AWS Lambda
- Amazon RDS for PostgreSQL
- Amazon SES
- AWS Secrets Manager
- Amazon CloudWatch

Optional services for an expanded diagram:

- Amazon SQS
- AWS Step Functions
- Amazon S3
- Amazon Bedrock

## Main Architecture To Draw

### Core flow

1. `Amazon EventBridge Scheduler`
   - Triggers scheduled jobs
   - Example times:
     - 06:00 crawl
     - 07:00 tagging + report generation
     - 08:00 mail delivery

2. `AWS Lambda - Crawler`
   - Runs crawler code
   - Pulls source data from:
     - KISA
     - RSS feeds
     - other future sources

3. `Amazon RDS for PostgreSQL - raw_issues`
   - Stores crawled raw issue data
   - Example fields:
     - source
     - title
     - content
     - url
     - published_at

4. `AWS Lambda - Tagger`
   - Uses the local `tag/` logic
   - Assigns:
     - `primary_audience`
     - `audience_tags`
     - `confidence`
     - `reason`

5. `Amazon RDS for PostgreSQL - tagging metadata`
   - Stores tagging/classification results

6. `AWS Lambda - Report Builder`
   - Uses the local `llm/` logic
   - Builds audience-specific reports
   - Calls one of:
     - `Anthropic API` directly
     - or `Amazon Bedrock` if the architecture is AWS-only

7. `Amazon RDS for PostgreSQL - reports`
   - Stores generated reports

8. `AWS Lambda - Mailer`
   - Loads active subscribers
   - Selects matching audience reports
   - Sends email

9. `Amazon SES`
   - Delivers report emails to subscribers

10. `AWS Secrets Manager`
   - Stores:
     - Anthropic API key
     - database credentials
     - mail-related secrets if needed

11. `Amazon CloudWatch`
   - Logs Lambda runs
   - Error monitoring
   - Alarms/metrics

## Diagram Layout Guidance

Use a top-down flow.

Recommended layout:

1. Top row:
   - External data sources
   - EventBridge Scheduler

2. Middle vertical flow:
   - Lambda Crawler
   - RDS raw_issues
   - Lambda Tagger
   - RDS tagging metadata
   - Lambda Report Builder
   - RDS reports
   - Lambda Mailer
   - SES

3. Side services:
   - Secrets Manager connected to Lambda functions
   - CloudWatch connected to all Lambda functions

## External Systems To Show

These are outside AWS and should be visually separated.

- KISA
- RSS feeds
- Anthropic API
- Email subscribers

If using Bedrock version instead of direct Anthropic API, replace external Anthropic API with Amazon Bedrock inside AWS.

## Required Connections

Show these arrows clearly:

- EventBridge Scheduler -> Lambda Crawler
- Lambda Crawler -> RDS raw_issues
- RDS raw_issues -> Lambda Tagger
- Lambda Tagger -> RDS tagging metadata
- RDS raw_issues -> Lambda Report Builder
- RDS tagging metadata -> Lambda Report Builder
- Lambda Report Builder -> Anthropic API or Amazon Bedrock
- Lambda Report Builder -> RDS reports
- RDS reports -> Lambda Mailer
- Lambda Mailer -> Amazon SES
- Amazon SES -> Subscribers
- Secrets Manager -> all Lambda functions
- all Lambda functions -> CloudWatch

## Diagram Variants To Produce

Please create two versions if possible.

### Version A: MVP

Use only:

- EventBridge Scheduler
- Lambda
- RDS PostgreSQL
- SES
- Secrets Manager
- CloudWatch
- External Anthropic API

This is the simplest deployable version.

### Version B: Scaled / Future

Add:

- SQS between crawler/tagger/report steps
- Step Functions for orchestration
- S3 for raw HTML, attachments, or report archive
- Amazon Bedrock instead of external Anthropic API

This version should show a more robust asynchronous architecture.

## Diagram Labels

Use these exact function labels where possible:

- `Lambda: Crawler`
- `Lambda: Tagger`
- `Lambda: Report Builder`
- `Lambda: Mailer`

Use these data store labels:

- `RDS: raw_issues`
- `RDS: tagging metadata`
- `RDS: reports`

## Important Functional Notes

- Tagging happens before LLM report generation.
- Reports are audience-specific.
- One crawled issue may produce different report styles depending on audience strategy.
- Email sending should use stored report data, not re-run LLM generation at send time.
- Secrets should not be embedded in Lambda environment variables if Secrets Manager is being used in the diagram.

## Current Local Code Mapping

Show that the current codebase roughly maps like this:

- `app/crawlers/` -> Lambda: Crawler
- `tag/` -> Lambda: Tagger
- `llm/` -> Lambda: Report Builder
- future mailer module -> Lambda: Mailer

## Style Guidance

- Use standard AWS icons if available.
- Keep external systems outside the AWS boundary box.
- Use a single AWS account boundary unless there is a specific reason not to.
- Prefer clean arrows and short labels over detailed paragraphs inside the diagram.
- The diagram should remain readable on a slide or in a markdown document.

## Output Expectation

Preferred outputs:

1. A clean architecture diagram image
2. A Mermaid or draw.io compatible source
3. A short legend if needed

## Short Text Version

If the agent needs a very short summary for generating the diagram, use this:

`EventBridge Scheduler triggers Lambda-based crawler jobs. Crawled issues are stored in RDS. A Tagger Lambda classifies each issue by audience. A Report Builder Lambda reads raw issues and tagging results, calls Anthropic API or Bedrock, and stores generated reports in RDS. A Mailer Lambda reads stored reports and sends them to subscribers through SES. Secrets Manager provides credentials to Lambdas, and CloudWatch collects logs and alarms.`
