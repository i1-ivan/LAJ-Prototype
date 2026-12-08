Feature: System Reports
  Scenario: Supervisor accessing system reports
    Given the system is running
    When the supervisor requests a system report
    Then the system should provide an efficiency report

Feature: Thermostat Functionality Restrictions
  Scenario: Thermostat data access
    Given a connected thermostat
    When querying thermostat data
    Then only temperature values and settings should be available

Feature: Unit Signal Handling
  Scenario: Sending signals to HVAC units
    Given an operational HVAC unit
    When the system sends a control signal to the unit
    Then no feedback signal about signal realization should be provided

Feature: System Compatibility
  Scenario: Checking operating system compatibility
    Given the system installation
    When checking the operating system
    Then it should be running on Microsoft Windows NT

Feature: Internal Communication
  Scenario: Verifying inter-process communication
    Given the system is running on Windows NT
    When internal processes communicate
    Then the communication should use Windows NT operating system mechanisms

Feature: External Device Communication
  Scenario: Communicating with thermostats and HVAC units
    Given configured thermostat and HVAC units
    When the system communicates with these devices
    Then all communication should occur through their designated interfaces
