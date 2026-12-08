Feature: Emergency Dispatch System

  Background:
    Given the dispatch system is operational

  Scenario: Call-taker creates an incident with location and priority
    Given a call-taker is logged into the dispatch system
    When the call-taker creates an incident with a location and a priority
    Then the incident shall be recorded with the specified location and priority

  Scenario: Nearest available unit is assigned to a dispatched incident
    Given an incident has been dispatched
    And multiple units are available at varying distances from the incident location
    When the system assigns a unit to the incident
    Then the nearest available unit shall be assigned to the incident

  Scenario: Prevent assigning a unit already committed to another incident
    Given a unit is currently committed to an incident
    When a dispatcher attempts to assign that unit to a different incident
    Then the assignment shall be rejected
    And the unit shall remain assigned only to its original incident

  Scenario: Record the timeline of status changes for an incident
    Given an incident exists in the system
    When the incident undergoes one or more status changes
    Then each status change shall be recorded with its corresponding timestamp
    And the recorded timeline shall reflect the full sequence of status changes for the incident

  Scenario: Escalate an incident that remains unassigned beyond the threshold time
    Given an incident has been created and remains unassigned
    When the elapsed time since creation exceeds the defined escalation threshold
    Then the incident shall be escalated

  Scenario: Incident is not escalated when assigned within the threshold time
    Given an incident has been created
    When a unit is assigned to the incident before the escalation threshold is reached
    Then the incident shall not be escalated
