Feature: User Interaction with System Hyperlinks and User Management

  Scenario: Display hyperlinks and descriptions for user functions
    Given the user accesses the system interface
    When the system loads the user interface
    Then the system shall display the hyperlinks and descriptions for the user to perform the desired functions

  Scenario: User views hyperlinks and descriptions
    Given the user is on the system interface
    When the user looks at the interface
    Then the user shall be able to view the hyperlinks and descriptions listed

  Scenario: User selects a function by clicking a hyperlink
    Given the user is on the system interface
    When the user clicks on a hyperlink
    Then the system shall display the desired operational page for the user

  Scenario: Admin adds a new user with specified roles
    Given a user with admin privileges is logged into the system
    When the admin chooses to add a new user
    And the admin specifies the roles for the new user
    Then the system shall allow the admin to create a new user and associate the user with specified role(s)

  Scenario: Error message when adding an existing user
    Given a user with admin privileges is logged into the system
    When the admin attempts to add a new user
    And the new user is already found in the system
    Then the system shall display an error message indicating the user already exists
