Feature: Depositing and maintaining datasets

  Scenario: Deposit datasets through a simple web interface
    Given I am a depositor
    When I access the web interface for depositing datasets
    Then I should be able to deposit datasets without installing new software

  Scenario: Familiar user interface for depositing datasets
    Given I am a depositor
    When I use the user interface for depositing datasets
    Then the interface should be familiar to me
    And it should feel like all the University systems are joined up

  Scenario: Deposit datasets through Pure
    Given I am a depositor
    When I deposit datasets through Pure
    Then I should have a single one-stop shop for managing my research outputs

  Scenario: Deposit datasets through Virtual Research Environments and workflow tools
    Given I am a depositor
    When I deposit datasets through Virtual Research Environments and other workflow tools
    Then I should be able to continue working with tools with which I'm familiar

  Scenario: Deposit existing files without conversion
    Given I am a depositor
    When I deposit the files that I have
    Then I should not need to spend time finding the right version or converting to the right format
