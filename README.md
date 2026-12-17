# Cloud Microservices To-Do App

A to-do web app split into four Flask microservices behind an Nginx reverse proxy, with Redis for storage, run with Docker Compose. Final project for COS 442 Cloud Computing at the University of Maine.

The app was first deployed on Jetstream2, then migrated to AWS EC2.

## Architecture

```mermaid
flowchart LR
    browser([Browser]) --> nginx[Nginx :80]
    nginx --> todo[todo]
    nginx --> priority[priority]
    nginx --> due_date[due_date]
    todo --> todo_count[todo_count]
    todo --> priority
    todo --> due_date
    todo_count --> r1[(redis_todo)]
    priority --> r2[(redis_priority)]
    due_date --> r3[(redis_due_date)]
```

| Service | What it does | Host port |
| --- | --- | --- |
| `todo` | Serves the page (a form with title, priority and due date) and the `/todos` API, and calls the other three services to save, list and delete to-dos | 5007 |
| `todo_count` | Stores each to-do in Redis, under `/todo-count/todos` | 5008 |
| `priority` | Stores each to-do's priority, under `/priority/<id>` | 5006 |
| `due_date` | Stores each to-do's due date, under `/due_date/<id>` | 5005 |
| `nginx` | Reverse proxy: `/` and `/todos` go to `todo`, `/priority` to `priority`, `/due_date` to `due_date` | 80 |
| `redis_todo`, `redis_priority`, `redis_due_date` | Redis (`redis:alpine`), each with its own named volume | none |

Inside the Compose network every Flask service listens on port 5005. The `todo` image is built from `python:3.9-slim` and the other three from `python:3.10-alpine`. The code is in `COS_442_Cloud_Computing_Final_Project/base`, one folder per service plus `nginx/` and `docker-compose.yaml`.

## Run it locally

You need Docker with Docker Compose.

```bash
git clone https://github.com/Alexm-picard/COS-442-Cloud-Computing-Final-Project.git
cd COS-442-Cloud-Computing-Final-Project/COS_442_Cloud_Computing_Final_Project/base
docker compose up --build
```

Open http://localhost. Stop it with Ctrl+C. `docker compose down -v` also deletes the Redis volumes.

## Known issue

The configuration committed here predates the EC2 deployment, and two things in it don't match the Compose file:

- Each service connects to Redis at the host name `redis`, but the Compose file names the Redis containers `redis_todo`, `redis_priority` and `redis_due_date`.
- The `todo` service calls `todo_count` on port 5008 and `priority` on port 5006, but inside the Compose network both listen on port 5005.
