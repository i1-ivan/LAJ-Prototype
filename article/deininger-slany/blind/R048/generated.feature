Feature: System Navigation
  As a user, I want to see and use links to navigate to different functions
  so that I can perform tasks in the system.

  Scenario: User navigates to a function page
    Given a user is on a page displaying system functions
    Then the user should see hyperlinks for available functions with their descriptions
    When the user chooses a function by selecting its hyperlink
    Then the system should display the operational page for the chosen function

Feature: Admin User Creation
  As an administrator, I want to create new users
  so that they can access the system with appropriate permissions.

  Background:
    Given I am an administrator on the "Add New User" page

  Scenario: Administrator successfully adds a new user with specified roles
    When I create a new user with username "new.user" and the role "Editor"
    Then the system should confirm the user "new.user" has been created
    And the user "new.user" should be associated with the "Editor" role

  Scenario: Administrator attempts to add a user that already exists
    Given a user with the username "existing.user" already exists in the system
    When I attempt to create a new user with the username "existing.user"
    Then the system should display an error message indicating the user already exists
