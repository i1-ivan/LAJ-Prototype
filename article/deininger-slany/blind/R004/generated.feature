Feature: Dataset deposit and maintenance through familiar tools

  Scenario: Deposit and maintain a dataset through a simple web interface
    Given a depositor has a dataset to deposit
    When the depositor deposits the dataset through the web interface
    Then the dataset is deposited
    And the depositor can maintain the deposited dataset through the web interface
    And the depositor is not required to install additional software

  Scenario: Use a familiar University interface for dataset deposit
    Given a depositor is using the dataset deposit interface
    Then the interface is consistent with other University systems

  Scenario: Deposit and maintain a dataset through Pure
    Given a depositor has a dataset to deposit
    When the depositor deposits the dataset through Pure
    Then the dataset is deposited
    And the depositor can maintain the deposited dataset through Pure

  Scenario: Manage research outputs from Pure as a single point of access
    Given a depositor manages research outputs in Pure
    When the depositor accesses dataset deposit and maintenance through Pure
    Then the depositor can manage datasets from the same system as their other research outputs

  Scenario: Deposit and maintain a dataset through a Virtual Research Environment
    Given a depositor has a dataset to deposit
    When the depositor deposits the dataset through a Virtual Research Environment
    Then the dataset is deposited
    And the depositor can maintain the deposited dataset through the Virtual Research Environment

  Scenario: Deposit and maintain a dataset through another workflow tool
    Given a depositor has a dataset to deposit
    When the depositor deposits the dataset through a workflow tool
    Then the dataset is deposited
    And the depositor can maintain the deposited dataset through the workflow tool

  Scenario: Deposit existing dataset files without conversion
    Given a depositor has files for a dataset in their existing versions and formats
    When the depositor deposits the files
    Then the files are accepted for deposit without requiring the depositor to find different versions
    And the files are accepted for deposit without requiring the depositor to convert them to different formats
