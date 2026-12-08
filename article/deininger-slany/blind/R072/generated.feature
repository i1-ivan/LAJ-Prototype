Feature: User Interface and User Management

  Background:
    Given the system is displaying the hyperlinks and descriptions

  Scenario: User views hyperlinks and descriptions
    Given the user is logged in
    Then the user can view the hyperlinks and descriptions listed

  Scenario: User selects a function
    Given the user is logged in
    When the user clicks a hyperlink
    Then the system displays the desired operational page

  Scenario: Admin adds a new user
    Given the user is an admin
    When the admin attempts to add a new user with specified role(s)
    Then the system creates the new user and associates the user with the specified role(s)

  Scenario: Admin attempts to add an existing user
    Given the user is an admin
    When the admin attempts to add a new user that already exists in the system
    Then the system displays an error message
