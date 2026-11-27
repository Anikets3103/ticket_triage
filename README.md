# Design Note – Support Ticket Triage

- **Scalable Architecture:** For 50,000 tickets per day, I would use an asynchronous queue-based architecture. Incoming tickets would be added to a queue and processed by multiple workers, allowing the system to handle high traffic and scale workers when required.

- **Reliable Classification:** Each ticket would pass through preprocessing and an AI classification pipeline that predicts its category and priority. The system would validate model outputs before accepting them.

- **Human-in-the-Loop:** Predictions with low reliability, missing information, conflicting signals or potentially critical priorities would be sent to a human review queue instead of being automatically processed.

- **Fault Tolerance:** I would implement API timeouts, limited retries, error logging and fallback handling. Failed predictions would never be silently treated as successful classifications. Each ticket would have a processing status to prevent duplicate handling.

- **Continuous Monitoring:** I would monitor classification accuracy, priority errors, processing latency, failure rates, human review rates and category distribution. A sample of automatically processed tickets would also be checked by human reviewers.

- **Long-Term Maintenance:** After deployment, I would periodically evaluate predictions against human-verified results, monitor changes in ticket patterns and identify model performance degradation. If accuracy drops, I would adjust thresholds, update the model or roll back to a previously validated version.
