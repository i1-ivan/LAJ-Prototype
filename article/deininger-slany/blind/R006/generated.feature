Feature: THEMAS reporting to supervisor
  As a supervisor
  I want to receive system reports
  So that the system can be run efficiently

  Scenario: Supervisor receives operational reports
    Given the THEMAS system is running
    When operational information is generated
    Then the system shall provide that information in the form of reports to the supervisor

Feature: Thermostat data provision

  Scenario: Thermostat provides only temperature values and settings
    Given a thermostat is connected to the THEMAS system
    When the system requests data from the thermostat
    Then the thermostat shall provide temperature values
    And the thermostat shall provide temperature settings
    And the thermostat shall provide no other data

Feature: Heating and cooling unit signal feedback

  Scenario: No confirmation signal is available after sending a signal to a unit
    Given the THEMAS system sends a signal to a heating or cooling unit
    When the system attempts to determine whether the signal was realized by the unit
    Then no signal shall be available to confirm that the sent signal was realized

Feature: Operating system platform

  Scenario: THEMAS runs on the required operating system
    Given the THEMAS system is deployed
    Then the system shall run on the Microsoft Windows NT operating system

  Scenario: Internal process communications operate on the required operating system
    Given the THEMAS system is running on Microsoft Windows NT
    When internal processes communicate with each other
    Then all internal process communications shall operate on the Microsoft Windows NT operating system

Feature: Communication with thermostats and units

  Scenario: Communication with a thermostat occurs through the interface
    Given the THEMAS system needs to communicate with a thermostat
    When the communication takes place
    Then the communication shall be done through the interface to the thermostat

  Scenario: Communication with a heating or cooling unit occurs through the interface
    Given the THEMAS system needs to communicate with a heating or cooling unit
    When the communication takes place
    Then the communication shall be done through the interface to the unit
