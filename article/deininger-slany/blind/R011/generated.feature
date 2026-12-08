Feature: Emergency Dispatch System

  Scenario: Create an incident with location and priority
    Given a call-taker is logged into the system
    When the call-taker creates a new incident
    Then the incident should have a location
    And the incident should have a priority

  Scenario: Assign nearest available unit to dispatched incident
    Given an incident is created with a location
    And there are available units
    When the system assigns a unit to the incident
    Then the nearest available unit should be assigned to the incident

  Scenario: Prevent assigning a unit already committed to another incident
    Given a unit is committed to an existing incident
    When the system attempts to assign the unit to a new incident
    Then the system should prevent the assignment

  Scenario: Record timeline of status changes for each incident
    Given an incident is created
    When the status of the incident changes
    Then the system should record the timeline of status changes

  Scenario: Escalate unassigned incident beyond threshold time
    Given an incident is created and remains unassigned
    And the threshold time for assignment has passed
    When the system checks the status of the incident
    Then the incident should be escalated
