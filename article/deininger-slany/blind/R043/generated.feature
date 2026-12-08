Feature: 2010 Blitdraft function access and user administration

  Scenario: User views the hyperlinks and descriptions specified in the related UIS
    Given the related UIS specifies hyperlinks and descriptions for available functions
    When the user views the available functions
    Then the system displays all hyperlinks specified in the related UIS
    And the system displays the description for each hyperlink specified in the related UIS

  Scenario: User chooses a function by clicking its hyperlink
    Given the related UIS specifies a hyperlink for a function
    And the system is displaying that hyperlink
    When the user clicks the hyperlink
    Then the system displays the operational page specified for that function

  Scenario: Admin creates a new user and assigns specified roles
    Given a user has admin privileges
    And the new user is not found in the Blitdraft system
    When the admin creates the new user with specified role(s)
    Then the system adds the new user
    And the system associates the new user with the specified role(s)

  Scenario: Admin attempts to create a user that already exists
    Given a user has admin privileges
    And the new user is found in the Blitdraft system
    When the admin attempts to create the new user
    Then the system displays an error message
