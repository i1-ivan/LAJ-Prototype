Feature: Dataset Deposit and Management

  Background:
    Given the depositor is logged into the web interface

  Scenario: Deposit datasets through a simple web interface
    When the depositor selects the option to deposit a dataset
    And the depositor uploads the dataset files
    Then the dataset should be successfully deposited
    And the depositor should receive a confirmation of the deposit

  Scenario: Maintain datasets through the web interface
    When the depositor accesses their deposited datasets
    And the depositor makes changes to a dataset
    Then the changes should be saved successfully
    And the depositor should receive a confirmation of the update

  Scenario: Familiar user interface for depositors
    Given the depositor is using the web interface
    Then the interface should be consistent with other University systems

  Scenario: Deposit datasets through Pure
    When the depositor chooses to deposit a dataset through Pure
    And the depositor uploads the dataset files
    Then the dataset should be successfully deposited in Pure
    And the depositor should receive a confirmation of the deposit

  Scenario: Deposit datasets through Virtual Research Environments
    When the depositor uses a Virtual Research Environment to deposit a dataset
    And the depositor uploads the dataset files
    Then the dataset should be successfully deposited
    And the depositor should receive a confirmation of the deposit

  Scenario: Deposit files without format conversion
    When the depositor uploads files in their original format
    Then the files should be accepted for deposit without requiring conversion
    And the depositor should receive a confirmation of the deposit
