"""
Celery Configuration for Financial Document Analyzer
"""

# Redis broker
broker_url = 'redis://localhost:6379/0'
result_backend = 'redis://localhost:6379/0'

# Serialization
task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']

# Timezone
timezone = 'UTC'
enable_utc = True

# Task settings
task_track_started = True
task_time_limit = 300  # 5 minutes max
task_soft_time_limit = 240  # 4 minutes soft limit

# Result settings
result_expires = 3600  # Results expire after 1 hour

# Worker settings
worker_prefetch_multiplier = 1
worker_max_tasks_per_child = 50
