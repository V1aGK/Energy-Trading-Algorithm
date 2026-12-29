import numpy as np
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

def split_year(df,year):
    """
    Splits the dataframe into training and testing sets based on the specified year.
    
    Parameters:
    df (pd.DataFrame): The input dataframe with a datetime index.
    year (int): The year to split the data on. Data before this year will be used for training, 
    and data for this year only will be used for testing.
    
    Returns:
    tuple: A tuple containing the training and testing dataframes.
    """
    df_danish_time = df.tz_convert("Europe/Copenhagen")
    train_df = df_danish_time[df_danish_time.index.year < year]
    test_df = df_danish_time[df_danish_time.index.year == year]
    return train_df, test_df

def compute_metrics(actual, predicted):
    """
    Computes the Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), 
    and sMAPE(Symmetric Mean Absolute Percentage Error) between 
    the actual and predicted values.
   
    
    Parameters:
    actual (pd.Series): The actual values.
    predicted (pd.Series): The predicted values.
    
    Returns:
    dict: A dictionary containing the computed metrics.
    """
    mae = mean_absolute_error(actual, predicted)
    rmse = root_mean_squared_error(actual, predicted)
    
    # Calculate sMAPE
    denominator = (np.abs(actual) + np.abs(predicted)) / 2
    smape =  np.mean(np.where(denominator != 0, np.abs(actual - predicted) / denominator, 0)) * 100
    
    return {
        "MAE": mae,
        "RMSE": rmse,
        "sMAPE": smape
    }

def walk_forward(df, features, target, make_model, years): 
        """
        Performs walk-forward validation on the given dataframe using the specified model.
        
        Parameters:
        df (pd.DataFrame): The input dataframe with a datetime index.
        features (list): List of feature column names.
        target (str): The target column name.
        model: The machine learning model to be used for training and prediction.
        years (list): List of years to perform walk-forward validation on.
        
        Returns:
        dict: A dictionary containing the computed metrics for each year.
        """
        results = {}
        
        for year in years:
            train_df, test_df = split_year(df, year)
            X_train = train_df[features]
            y_train = train_df[target]
            X_test = test_df[features]
            y_test = test_df[target]

            model = make_model()
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            metrics = compute_metrics(y_test, y_pred)
            results[year] = metrics
            
            print(f"Year {year} - MAE: {metrics['MAE']:.2f}, RMSE: {metrics['RMSE']:.2f}, sMAPE: {metrics['sMAPE']:.2f}%")
        
        return results