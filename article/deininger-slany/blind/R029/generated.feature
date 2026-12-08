Feature: THEMAS System Functionality

  Scenario: Providing reports to the supervisor
    Given the supervisor requests a report
    When the system generates the report
    Then the system should provide the report to the supervisor

  Scenario: Thermostat functionality
    Given a thermostat is operational
    When the thermostat measures temperature
    Then the thermostat shall provide the temperature value
    And the thermostat shall provide the temperature setting

  Scenario: Signal communication with heating or cooling units
    Given a signal is sent to a heating or cooling unit
    When the signal is sent
    Then no signal shall be available to determine if the signal was realized by the unit

  Scenario: Operating system compatibility
    Given the THEMAS system is installed
    When the system is run
    Then the system shall operate on the Microsoft ® Windows NT™ operating system

  Scenario: Internal process communications
    Given the internal processes are initiated
    When the processes communicate
    Then all communications shall operate on the Microsoft ® Windows NT™ operating system

  Scenario: Communication with thermostats and units
    Given a communication request is made to a thermostat or heating/cooling unit
    When the request is sent
    Then the communication shall be done through the interface to these units
