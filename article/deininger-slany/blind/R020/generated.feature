Feature: Emergency Dispatch System Incident Management

  Scenario: Creating a new incident
    Given a call-taker is logged into the system
    When they create a new incident with location "123 Main St" and priority "High"
    Then the incident should be recorded with location "123 Main St" and priority "High"

  Scenario: Assigning nearest available unit
    Given an incident exists with location "456 Oak Ave"
    And available units exist at locations "400 Oak Ave" and "500 Oak Ave"
    When the system assigns the nearest unit
    Then unit at "400 Oak Ave" should be assigned to the incident

  Scenario: Preventing assignment of committed unit
    Given a unit is already assigned to another incident
    When the system attempts to assign that unit to a new incident
    Then the assignment should be rejected
    And the unit should remain assigned to the original incident

  Scenario: Recording incident status timeline
    Given an incident exists in "Created" status
    When the incident status changes to "Assigned"
    Then the status change with timestamp should be recorded in the incident history
    And when the status changes to "Resolved"
    Then the status change with timestamp should be recorded in the incident history

  Scenario: Escalating unassigned incidents
    Given an incident has remained unassigned for 10 minutes
    And the escalation threshold is 5 minutes
    When the system checks for escalations
    Then the incident should be marked as "Escalated"
    And the appropriate supervisors should be notified
