Feature: THEMAS System Core Requirements

  Feature: Supervisor Reporting
    As a supervisor, I need system reports so that I can run the system efficiently.

    Scenario: System provides operational reports to the supervisor
      Given the THEMAS system is operational
      When the supervisor requests a system report
      Then the system shall provide a report containing information needed to run the system efficiently

  Feature: Thermostat Data Scope
    As a system integrator, I need thermostats to expose only temperature-related data.

    Scenario: Thermostat exposes only temperature values and settings
      Given a thermostat is connected to the THEMAS system
      When the system queries the thermostat for data
      Then the thermostat shall only provide temperature values and temperature settings
      And the thermostat shall not provide any other type of data

  Feature: Heating and Cooling Unit Signal Confirmation
    As a system architect, I need to ensure the system does not rely on unit-side confirmation of signals.

    Scenario: No confirmation signal is available after sending a control signal
      Given a signal is sent to a heating or cooling unit
      When the THEMAS system attempts to determine whether the unit realized the signal
      Then no signal shall be available to confirm that the unit realized the sent signal

  Feature: Operating System Platform
    As a system architect, I need the THEMAS system to run on a specific operating system.

    Scenario: THEMAS system runs on Microsoft Windows NT
      Given the THEMAS system is deployed
      When the system is installed and executed
      Then the system shall run on the Microsoft Windows NT operating system

    Scenario: Internal process communications operate on Windows NT
      Given the THEMAS system is deployed
      When internal processes communicate with each other
      Then all internal process communications shall operate on the Microsoft Windows NT operating system

  Feature: Interface-Mediated Communication with Thermostats and Units
    As a system architect, I need all communication with thermostats and heating/cooling units to go through a defined interface.

    Scenario: Communication with thermostats occurs through the interface
      Given a thermostat is connected to the THEMAS system
      When the THEMAS system communicates with the thermostat
      Then the communication shall occur through the interface to the thermostat

    Scenario: Communication with heating and cooling units occurs through the interface
      Given a heating or cooling unit is connected to the THEMAS system
      When the THEMAS system communicates with the heating or cooling unit
      Then the communication shall occur through the interface to the heating or cooling unit
