Feature: Function navigation via hyperlinks

  Background:
    Given the user is on a page that lists available functions

  Scenario: Hyperlinks and descriptions are displayed
    When the page is loaded
    Then the system displays the hyperlinks for the available functions as specified in the related UIS
    And the system displays the descriptions for the available functions

  Scenario: User views the listed hyperlinks and descriptions
    When the user reviews the listed functions
    Then the user can see the hyperlinks and their descriptions

  Scenario: User chooses a function by clicking its hyperlink
    Given the hyperlinks and descriptions are displayed
    When the user clicks a function hyperlink
    Then the system opens the desired operational page corresponding to that function

Feature: User administration

  Background:
    Given a user with admin privileges is authenticated

  Scenario: Admin creates a new user and associates roles
    Given a user does not already exist in the system
    When the admin adds the new user and associates the user with the specified roles
    Then the system creates the new user
    And the new user is associated with the specified roles

  Scenario: Admin attempts to create a user that already exists
    Given a user already exists in the system
    When the admin attempts to add that user
    Then the system displays an error message indicating the user is already found in the system
    And the system does not create a duplicate user
