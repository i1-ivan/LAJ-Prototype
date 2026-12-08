Feature: User Navigation and Admin Functions
  As a user
  I want to interact with the system through hyperlinks
  So I can perform desired functions

  Scenario: Viewing available functions
    Given I am on the system's main page
    When the page loads
    Then I should see hyperlinks with descriptions of available functions

  Scenario: Selecting a function
    Given I am viewing available function hyperlinks
    When I click on a hyperlink
    Then I should be taken to the corresponding operational page

  Feature: Admin User Management
    As an admin user
    I want to manage user accounts
    So I can control system access

    Scenario: Creating a new user
      Given I am logged in as an admin
      And I am on the user management page
      When I create a new user with valid details
      And I assign them specified roles
      Then the new user should be created successfully
      And the user should have the assigned roles

    Scenario: Attempting to create a duplicate user
      Given I am logged in as an admin
      And an existing user with username "testuser" exists
      And I am on the user management page
      When I attempt to create a new user with username "testuser"
      Then I should see an error message about duplicate users
