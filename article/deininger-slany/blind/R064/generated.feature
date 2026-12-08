Feature: User Functionality and Administration

  Background:
    Given the system is initialized

  Scenario: Display hyperlinks and descriptions
    When the user accesses the system
    Then the system shall display the hyperlinks and descriptions for the user to perform the desired functions

  Scenario: View hyperlinks and descriptions
    When the user navigates to the functions page
    Then the user shall be able to view the hyperlinks and descriptions listed

  Scenario: Choose a function by clicking a hyperlink
    Given the user is on the functions page
    When the user clicks on a hyperlink
    Then the system shall display the desired operational page for the user

  Scenario: Add a new user with admin privileges
    Given the user has admin privileges
    When the user adds a new user with specified role(s)
    Then the new user shall be created and associated with the specified role(s)

  Scenario: Error message for existing user
    Given the user has admin privileges
    When the user attempts to add a new user that already exists in the system
    Then the system shall display an error message indicating the user is found in the system
