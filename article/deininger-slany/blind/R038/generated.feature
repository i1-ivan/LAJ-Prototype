Feature: THEMAS System Functionality

  Scenario: Provide reports to the supervisor
    Given the system is operational
    When the system generates reports
    Then the reports should provide information to the supervisor
    And the information should enable efficient system operation

  Scenario: Thermostat functionality
    Given a thermostat is connected to the system
    When the thermostat provides data
    Then it should only provide temperature values
    And it should only provide temperature settings

  Scenario: Signal realization to heating or cooling units
    Given a signal is sent to a heating or cooling unit
    When the signal is processed
    Then no feedback signal should be available to the THEMAS system
    And the system should not determine if the signal was realized by the unit

  Scenario: Operating system compatibility
    Given the THEMAS system is installed
    When the system is running
    Then it should be compatible with Microsoft Windows NT operating system

  Scenario: Internal process communication
    Given the system is running on Microsoft Windows NT
    When internal processes communicate
    Then all communications should operate on this operating system

  Scenario: Communication with thermostats and units
    Given the system needs to communicate with thermostats or heating and cooling units
    When communication is initiated
    Then it should be done through the interface to these units
