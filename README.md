# Smart Text Categorization Tool

## Overview

A Django-based application that enables multiple users to upload CSV files,generate custom rules for dynamic regular expressions, process records based on these rules, and generate results as CSV/Excel files along with associated analytics.

## Project Specifications

1. Backend
   1. Python version - 3.11.8
   2. Django - 5.2.7
2. Frontend
   1. Django templating engine
   2. HTMX
   3. Bootstrap 5
3. Database
   1. PostgreSQL 17
4. Regex Engine
   1. Python in-build re library
   2. Can be expanded to spaCy in the future

## Deployment Option

1. Tested on Ubuntu 24.04 (LTS) x64 on DigitalOcean (any provider DigitalOcean/AWS/Own will do).
2. PostgreSQL 17 database can be on the same server or a managed instance.
3. https://www.digitalocean.com/community/tutorials/how-to-set-up-django-with-postgres-nginx-and-gunicorn-on-ubuntu

## Key Features at Present

### 1. Data Ingestion

* Users can upload any of the following - Xlsx, Xls, or Csv files through a "Projects" interface.
* In-built data pro-processing.
* The files are ingested into a PostgreSQL database for processing and persistence of records.
* Every file upload leads to generation of a new project for data organization.
* Fixed column requirements (can be made flexible).

### 2. Data Processing with Rules

* Dynamic Regular expression-based rules engine for data extraction.
* Rules can be created,deleted,and modified.
* Straightforward "Apply Rules" functionality to process uploaded data at individual project level.
* Each rule is associated with “Category” and “Severity”.
* Fast processing performance with white box view of extraction.
* Re-processable: can modify rules and reapply to the same dataset.

### 3. Data Management & Viewing

* Paginated record viewing.
* Search on all columns.
* All ingested records are accessible and viewable.

### 4. Analytics & Export

* Analytics dashboard for each run, at present it displays the categories with a count of flagged records.
* Export to CSV; project level - all records or flagged ones.
* Analytics help users understand processing outcomes and optimize rules.

## Drawbacks of Current Approach

* Given the rule-based nature of regular expressions, the system will generate False Positives.
* For example: “OSHA” violations are very severe in nature. But just searching for the term “OSHA” will flag records where “OSHA” training is being provided as well.
* To overcome this, one needs to take the context into account or add additional rules to the regex which will negate such occurrences. To do so, we need to analyse a lot more data. It is natural that most Logbook entries will be “normal”, not severe or critical. Thus, a lot of records of normal entries and few of severe ones.

## Potential Improvements

* Convert the rules based system to an embedding based system (taking into account the context of entries).
  * To achieve this, we can make use of either open-source models or proprietary ones. Our use case is simple so the former would work well and will be cost effective.
* Implementation of task queues (Celery + Redis/RabbitMQ) to scale the system. At present, it is designed for internal use.
* For analytics, the Django project is divided into “core” and “analytics” apps. The analytics app has extensive scope of expansion, hence the separate app. For example, generating visual insights into “training sessions”, locations/businesses served, time and effort of team members, and so on.
