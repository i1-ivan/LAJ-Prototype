Feature: Emergency Dispatch System

  Scenario: Create an incident with location and priority
    Given a call-taker is authorized to create incidents
    When the call-taker creates an incident with location "123 Main Street" and priority "High"
    Then an incident shall exist with location "123 Main Street"
    And the incident shall have priority "High"

  Scenario: Assign the nearest available unit to a dispatched incident
    Given a dispatched incident exists at location "123 Main Street"
    And the incident is unassigned
    And the following units exist:
      | unit | status    | distance_to_incident |
      | U1   | available | 5 km                 |
      | U2   | available | 2 km                 |
      | U3   | available | 8 km                 |
    When the system assigns a unit to the incident
    Then unit "U2" shall be assigned to the incident

  Scenario: Do not assign a unit that is already committed to another incident
    Given a dispatched incident "INC-1" exists
    And unit "U1" is committed to incident "INC-1"
    And a dispatched incident "INC-2" exists
    And incident "INC-2" is unassigned
    And unit "U1" is the nearest unit to incident "INC-2"
    When the system assigns a unit to incident "INC-2"
    Then unit "U1" shall not be assigned to incident "INC-2"

  Scenario: Assign the nearest available unit when a nearer unit is committed
    Given a dispatched incident "INC-1" exists
    And unit "U1" is committed to incident "INC-1"
    And a dispatched incident "INC-2" exists
    And incident "INC-2" is unassigned
    And the following units exist:
      | unit | status    | distance_to_INC-2 |
      | U1   | committed | 1 km              |
      | U2   | available | 3 km              |
      | U3   | available | 6 km              |
    When the system assigns a unit to incident "INC-2"
    Then unit "U2" shall be assigned to incident "INC-2"
    And unit "U1" shall remain committed to incident "INC-1"

  Scenario: Record the timeline of status changes for an incident
    Given the current time is "2026-07-03T09:00:00Z"
    When a call-taker creates incident "INC-1" with location "123 Main Street" and priority "High"
    And the current time is "2026-07-03T09:01:00Z"
    And incident "INC-1" is dispatched
    And the current time is "2026-07-03T09:02:00Z"
    And unit "U1" is assigned to incident "INC-1"
    Then the timeline for incident "INC-1" shall contain the following status changes in order:
      | status     | timestamp              |
      | created    | 2026-07-03T09:00:00Z   |
      | dispatched | 2026-07-03T09:01:00Z   |
      | assigned   | 2026-07-03T09:02:00Z   |

  Scenario: Escalate an incident that remains unassigned beyond the threshold time
    Given the incident escalation threshold is 10 minutes
    And the current time is "2026-07-03T09:00:00Z"
    And dispatched incident "INC-1" is unassigned
    When the current time is "2026-07-03T09:11:00Z"
    And the system evaluates incidents for escalation
    Then incident "INC-1" shall be escalated

  Scenario: Do not escalate an incident before the threshold time has been exceeded
    Given the incident escalation threshold is 10 minutes
    And the current time is "2026-07-03T09:00:00Z"
    And dispatched incident "INC-1" is unassigned
    When the current time is "2026-07-03T09:10:00Z"
    And the system evaluates incidents for escalation
    Then incident "INC-1" shall not be escalated

  Scenario: Do not escalate an incident that has been assigned before the threshold time is exceeded
    Given the incident escalation threshold is 10 minutes
    And the current time is "2026-07-03T09:00:00Z"
    And dispatched incident "INC-1" is unassigned
    And the current time is "2026-07-03T09:05:00Z"
    And unit "U1" is assigned to incident "INC-1"
    When the current time is "2026-07-03T09:11:00Z"
    And the system evaluates incidents for escalation
    Then incident "INC-1" shall not be escalated
