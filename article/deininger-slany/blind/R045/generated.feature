Feature: THEMAS operational reporting, interfaces, and platform constraints

  Scenario: Supervisor receives operational reports
    Given a supervisor needs information to run THEMAS efficiently
    When the supervisor requests system reports
    Then THEMAS provides information to the supervisor in the form of reports

  Scenario: Thermostats provide only temperature-related data
    Given a thermostat is connected to THEMAS
    When THEMAS receives information from the thermostat
    Then the thermostat information consists only of temperature values and temperature settings

  Scenario: THEMAS cannot determine whether a heating unit realized a sent signal
    Given a heating unit is connected to THEMAS
    When THEMAS sends a signal to the heating unit
    Then no signal is available to THEMAS to determine whether the heating unit realized the sent signal

  Scenario: THEMAS cannot determine whether a cooling unit realized a sent signal
    Given a cooling unit is connected to THEMAS
    When THEMAS sends a signal to the cooling unit
    Then no signal is available to THEMAS to determine whether the cooling unit realized the sent signal

  Scenario: THEMAS runs on Microsoft Windows NT
    Given the operating system is Microsoft Windows NT
    When THEMAS is started
    Then THEMAS runs on Microsoft Windows NT

  Scenario: Internal process communications operate on Microsoft Windows NT
    Given THEMAS is running on Microsoft Windows NT
    When internal THEMAS processes communicate
    Then all internal process communications operate on Microsoft Windows NT

  Scenario Outline: External unit communication uses the unit interface
    Given a <unit> is connected to THEMAS
    When THEMAS communicates with the <unit>
    Then the communication is done through the interface to the <unit>

    Examples:
      | unit          |
      | thermostat    |
      | heating unit  |
      | cooling unit  |
