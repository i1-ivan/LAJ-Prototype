Feature: Emergency Dispatch System
  As a call-taker
  I want to manage incidents and units efficiently
  So that emergency responses are effective and timely

  Background:
    Given the system has a list of available units with their locations
    And the system has a list of incidents with their locations and priorities

  Scenario: Create an incident with location and priority
    Given a call-taker is logged in to the system
    When the call-taker creates a new incident with a location and priority
    Then the incident is added to the list of incidents
    And the incident has the specified location and priority

  Scenario: Assign the nearest available unit to a dispatched incident
    Given an incident is created and dispatched
    And there are available units in the system
    When the system assigns a unit to the incident
    Then the nearest available unit is assigned to the incident

  Scenario: Prevent assigning a unit that is already committed to another incident
    Given a unit is already assigned to an incident
    And another incident is created and dispatched
    When the system attempts to assign the unit to the new incident
    Then the system does not assign the unit to the new incident
    And an error message is displayed indicating the unit is already committed

  Scenario: Record the timeline of status changes for each incident
    Given an incident is created and dispatched
    And the incident status changes over time
    Then the system records the timeline of status changes for the incident

  Scenario: Escalate an incident that remains unassigned beyond a threshold time
    Given an incident is created and dispatched
    And the incident remains unassigned beyond the threshold time
    When the system checks the incident status
    Then the incident is escalated to the next level of priority
    And a notification is sent to the call-taker indicating the escalation
