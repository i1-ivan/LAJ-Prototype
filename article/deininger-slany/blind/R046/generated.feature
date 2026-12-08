Feature: Emergency Dispatch System

  Background:
    Given the system is operational

  Scenario: Create an incident
    Given a call-taker is logged into the system
    When the call-taker creates an incident with a location and priority
    Then the incident should be recorded in the system

  Scenario: Assign the nearest available unit
    Given an incident has been created
    When the system assigns the nearest available unit to the incident
    Then the unit should be marked as dispatched to the incident

  Scenario: Prevent assigning a committed unit
    Given a unit is already committed to another incident
    When the system attempts to assign that unit to a new incident
    Then the unit should not be assigned to the new incident

  Scenario: Record timeline of status changes
    Given an incident exists in the system
    When the status of the incident changes
    Then the timeline of status changes should be recorded for that incident

  Scenario: Escalate unassigned incident
    Given an incident remains unassigned beyond the threshold time
    When the threshold time is reached
    Then the incident should be escalated according to the escalation protocol
