Feature: Supervisor Reporting
  As a supervisor
  I want to access system reports
  So that I can run the system efficiently

  Scenario: Supervisor requests a system report
    Given the system has collected operational data
    When the supervisor requests a system report
    Then the system provides a report with efficiency information

Feature: Hardware Communication
  To monitor and control the environment
  The system must communicate with thermostats and HVAC units
  Following specific communication protocols

  Scenario: The system reads data from a thermostat
    Given a thermostat is connected to the system
    When the system requests data from the thermostat
    Then the data received contains only the current temperature value and the temperature setting

  Scenario: The system sends a command to an HVAC unit
    Given a heating or cooling unit is connected to the system
    When the system sends a signal to the unit
    Then the system does not expect or receive a confirmation that the signal was realized by the unit

  Scenario: All communication with hardware is through a defined interface
    Given a thermostat or HVAC unit is connected to the system
    When the system communicates with the device
    Then the communication is performed exclusively through the designated hardware interface

Feature: System Operating Environment
  To ensure stability and compatibility
  The system must run on its designated operating system
  And use its native communication mechanisms

  Scenario: Verifying the system's runtime environment
    Given the THEMAS system is running
    When the system's environment is checked
    Then the system must be running on the Windows NT operating system
    And all internal process communications must operate on that system
