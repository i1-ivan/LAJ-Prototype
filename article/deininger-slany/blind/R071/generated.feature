Feature: Dataset deposit and maintenance through multiple channels

  As a depositor
  I want to deposit and maintain datasets through familiar interfaces and tools
  So that I can manage my research outputs without additional software or effort

  Scenario: Deposit a dataset through the web interface without additional software
    Given I am a depositor with a dataset to submit
    When I access the deposit web interface using only my standard web browser
    Then I am able to deposit the dataset without installing any additional software
    And I am able to maintain the deposited dataset through the same web interface

  Scenario: Web interface reflects familiar University system styling
    Given I am a depositor who regularly uses other University systems
    When I access the deposit web interface
    Then the interface presents a look and feel consistent with other University systems
    And I recognise the interface as part of the joined-up University system landscape

  Scenario: Deposit and maintain a dataset through Pure
    Given I am a depositor managing my research outputs in Pure
    When I initiate a dataset deposit from within Pure
    Then the dataset is deposited without leaving Pure
    And I am able to maintain the deposited dataset from within Pure
    And Pure serves as a single point of access for managing my research outputs including datasets

  Scenario: Deposit and maintain a dataset through a Virtual Research Environment
    Given I am a depositor working within a Virtual Research Environment
    When I initiate a dataset deposit from within the Virtual Research Environment
    Then the dataset is deposited without switching to a separate deposit tool
    And I am able to maintain the deposited dataset from within the Virtual Research Environment

  Scenario: Deposit and maintain a dataset through another workflow tool
    Given I am a depositor working within a supported workflow tool other than Pure or a Virtual Research Environment
    When I initiate a dataset deposit from within that workflow tool
    Then the dataset is deposited without switching to a separate deposit tool
    And I am able to maintain the deposited dataset from within that workflow tool

  Scenario: Deposit files as they currently exist without conversion
    Given I have files in the format and version I currently use for my research
    When I deposit these files as a dataset
    Then the files are accepted in their existing format and version
    And I am not required to locate an alternative version of the files
    And I am not required to convert the files to a different format before deposit
