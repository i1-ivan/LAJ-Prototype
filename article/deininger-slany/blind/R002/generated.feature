Feature: THEMAS System Functionality

  Background:
    Given the THEMAS system is running on the Microsoft Windows NT operating system

  Scenario: Supervisor Reports
    Given the supervisor needs to run the system efficiently
    When the system generates reports
    Then the reports provide information to the supervisor

  Scenario: Thermostat Functionality
    Given a thermostat is connected to the THEMAS system
    When the thermostat provides data
    Then the data only includes temperature values and temperature settings

  Scenario: Signal Sent to Unit
    Given a signal is sent to a heating or cooling unit
    When the unit receives the signal
    Then the THEMAS system cannot determine if the signal was realized by the unit

  Scenario: Operating System Compatibility
    Given the THEMAS system is designed to run on the Microsoft Windows NT operating system
    When the system is installed on the operating system
    Then the system runs without errors

  Scenario: Internal Process Communications
    Given internal process communications are initiated
    When the communications are executed
    Then the communications operate on the Microsoft Windows NT operating system

  Scenario: Communication with Thermostats and Units
    Given communication with thermostats and heating and cooling units is initiated
    When the communication is executed
    Then the communication is done through the interface to these units
