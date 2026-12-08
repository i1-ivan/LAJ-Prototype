Feature: Emergency Incident Management
  As a dispatcher or call-taker, I need to manage emergency incidents
  to ensure a timely and effective response.

  Scenario: Create a new incident with location and priority
    Given a call-taker is logged into the system
    When the call-taker creates a new incident with priority "High" at "456 Elm Street"
    Then a new incident should exist with the status "New"
    And its location should be "456 Elm Street"
    And its priority should be "High"

  Scenario: Assign the nearest available unit to a dispatched incident
    Given a new incident exists for a location at "101 First Street"
    And unit "Medic 1" is available at "120 First Street"
    And unit "Medic 2" is available at "900 Ninth Street"
    When the incident is dispatched
    Then unit "Medic 1" should be assigned to the incident
    And the incident status should change to "Dispatched"

  Scenario: Prevent assigning a unit that is already committed
    Given unit "Engine 5" is committed to an active incident
    And a new incident is created at "321 Baker Street"
    When a dispatcher attempts to assign unit "Engine 5" to the new incident
    Then the system should prevent the assignment
    And the new incident should remain unassigned

  Scenario: Record the timeline of incident status changes
    Given a new incident has been created
    When the incident status is updated to "Dispatched"
    And the assigned unit reports they are "On Scene"
    And the incident is later marked as "Cleared"
    Then the incident's timeline must record the status changes in order: "New", "Dispatched", "On Scene", "Cleared"

  Scenario: Escalate an incident that remains unassigned beyond a time threshold
    Given the escalation threshold for "High" priority incidents is 5 minutes
    And a "High" priority incident is created and remains unassigned
    When 5 minutes have passed since the incident was created
    Then the incident's status should be "Escalated"
    And a supervisor should be notified
