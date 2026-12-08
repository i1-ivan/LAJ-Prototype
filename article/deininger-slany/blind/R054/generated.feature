```gherkin
Feature: 2010 Blitdraft System Navigation and User Administration

  Background:
    Given the user is on the system home page

  Scenario: Display hyperlinks and descriptions for available functions
    Given the user is authenticated
    When the home page loads
    Then the system shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS

  Scenario: User views the listed hyperlinks and descriptions
    Given the hyperlinks and descriptions are displayed
    When the user views the home page
    Then the user shall be able to view the hyperlinks and descriptions listed

  Scenario: User selects a function by clicking a hyperlink
    Given the hyperlinks and descriptions are displayed
    When the user clicks a hyperlink
    Then the user shall have chosen the function associated with that hyperlink

  Scenario: System displays the operational page after hyperlink selection
    Given the user has clicked a hyperlink
    When the system processes the selection
    Then the system shall display the desired operational page for the user

  Scenario: Admin user creates a new user and assigns roles
    Given a user with admin privileges is logged in
    And the new user does not exist in the system
    When the admin adds a new user with specified role(s)
    Then the new user shall be created and associated with the specified role(s) in the system

  Scenario: System displays error when new user already exists
    Given a user with admin privileges is logged in
    And the new user already exists in the system
    When the admin attempts to add the new user
    Then the system shall display an error message indicating the new user is found in the system
```
