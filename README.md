# Urban Flood Alert System

A prototype that uses machine learning to estimate flood probability and prepare alerts for areas of Nashik.

## Overview
The system takes 20 environmental, infrastructure and planning factors, such as monsoon intensity, drainage systems, deforestation, urbanization and dam quality. It predicts a flood probability, assigns an alert level and can notify the residents registered for the selected area by email and SMS.

## Features
- **Flood probability prediction** from 20 risk factors
- **Model comparison** between Linear Regression and Random Forest on unseen data
- **Three alert levels:** Yellow, Orange and Red
- **Location-based alerts** for areas of Nashik
- **Email and SMS notifications** using Gmail and the Twilio API
- **Safe dry-run mode** that previews alerts without sending them
- **Interactive dashboard** built with Streamlit

## How It Works
1. The model is trained on flood risk data.
2. The user selects a location and sets the risk factors.
3. The model predicts the flood probability.
4. An alert level is assigned based on that probability.
5. After confirmation, alerts are sent to the registered recipients.

## Tech Stack
Python, pandas, scikit-learn, Streamlit, Gmail, Twilio API

*This is a demonstration project and not an official flood warning service.*
