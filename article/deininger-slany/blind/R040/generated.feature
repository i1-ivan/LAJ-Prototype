Feature: Emergency incident dispatch management

  Background:
    Given the emergency dispatch system is operational

  Scenario: Call-taker creates an incident with location and priority
    Given a call-taker is handling an emergency call
    When the call-taker creates an incident with a location and a priority
    Then the incident is recorded with the specified location and priority

  Scenario: Assign the nearest available unit to a dispatched incident
    Given a dispatched incident at a known location
    And multiple available units at different distances from the incident
    When the system assigns a unit to the incident
    Then the nearest available unit is assigned to the incident

  Scenario: Prevent assigning a unit already committed to another incident
    Given a unit is already committed to another incident
    When an attempt is made to assign that unit to a new incident
    Then the assignment is rejected
    And the unit remains committed to its original incident

  Scenario: Record the timeline of status changes for an incident
    Given an existing incident
    When the incident's status changes over time
    Then each status change is recorded in the incident's timeline with its time of occurrence

  Scenario: Escalate an incident that remains unassigned beyond the threshold
    Given an incident that has remained unassigned
    When the unassigned duration exceeds the escalation threshold time
    Then the incident is escalated

  Scenario: Do not escalate an incident that is assigned within the threshold
    Given an unassigned incident
    When a unit is assigned before the escalation threshold time is exceeded
    Then the incident is not escalated
