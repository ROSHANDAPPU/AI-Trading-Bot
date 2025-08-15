import React, {useState, useEffect} from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  RefreshControl,
  Dimensions,
} from 'react-native';
import LinearGradient from 'react-native-linear-gradient';
import {LineChart} from 'react-native-chart-kit';
import Icon from 'react-native-vector-icons/MaterialIcons';

import {TradingAPIService} from '../services/TradingAPIService';
import MetricCard from '../components/MetricCard';
import AISignalCard from '../components/AISignalCard';
import PositionCard from '../components/PositionCard';

const {width} = Dimensions.get('window');

export default function DashboardScreen() {
  const [dashboardData, setDashboardData] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const data = await TradingAPIService.getDashboardData();
      setDashboardData(data);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadDashboardData();
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <Text style={styles.loadingText}>Loading Dashboard...</Text>
      </View>
    );
  }

  const chartData = {
    labels: ['1D', '7D', '30D', '90D', '1Y'],
    datasets: [
      {
        data: dashboardData?.performance?.chartData || [100, 105, 95, 110, 120],
        strokeWidth: 3,
        color: (opacity = 1) => `rgba(0, 122, 255, ${opacity})`,
      },
    ],
  };

  return (
    <LinearGradient colors={['#1a1a2e', '#16213e']} style={styles.container}>
      <ScrollView
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }>
        
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.title}>Trading Dashboard</Text>
          <Text style={styles.subtitle}>
            {new Date().toLocaleDateString('en-US', {
              weekday: 'long',
              year: 'numeric',
              month: 'long',
              day: 'numeric',
            })}
          </Text>
        </View>

        {/* Account Overview */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Account Overview</Text>
          <View style={styles.metricsGrid}>
            <MetricCard
              title="Balance"
              value={`$${dashboardData?.account?.balance?.toLocaleString() || '0'}`}
              change={dashboardData?.account?.dailyChange || 0}
              icon="account-balance"
            />
            <MetricCard
              title="Equity"
              value={`$${dashboardData?.account?.equity?.toLocaleString() || '0'}`}
              change={dashboardData?.account?.equityChange || 0}
              icon="trending-up"
            />
            <MetricCard
              title="Margin"
              value={`${dashboardData?.account?.margin?.toFixed(1) || '0'}%`}
              change={0}
              icon="pie-chart"
            />
            <MetricCard
              title="Open Positions"
              value={dashboardData?.account?.openPositions || 0}
              change={0}
              icon="list"
            />
          </View>
        </View>

        {/* Performance Chart */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Performance</Text>
          <View style={styles.chartContainer}>
            <LineChart
              data={chartData}
              width={width - 40}
              height={200}
              chartConfig={{
                backgroundColor: 'transparent',
                backgroundGradientFrom: '#1a1a2e',
                backgroundGradientTo: '#16213e',
                decimalPlaces: 1,
                color: (opacity = 1) => `rgba(255, 255, 255, ${opacity})`,
                labelColor: (opacity = 1) => `rgba(255, 255, 255, ${opacity})`,
                style: {borderRadius: 16},
                propsForDots: {
                  r: '6',
                  strokeWidth: '2',
                  stroke: '#007AFF',
                },
              }}
              bezier
              style={styles.chart}
            />
          </View>
        </View>

        {/* AI Signals */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>AI Signals</Text>
          {dashboardData?.aiSignals?.map((signal, index) => (
            <AISignalCard key={index} signal={signal} />
          )) || (
            <Text style={styles.noDataText}>No AI signals available</Text>
          )}
        </View>

        {/* Open Positions */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Open Positions</Text>
          {dashboardData?.positions?.map((position, index) => (
            <PositionCard key={index} position={position} />
          )) || (
            <Text style={styles.noDataText}>No open positions</Text>
          )}
        </View>

      </ScrollView>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#1a1a2e',
  },
  loadingText: {
    color: 'white',
    fontSize: 18,
  },
  header: {
    padding: 20,
    paddingTop: 60,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: 'white',
    marginBottom: 5,
  },
  subtitle: {
    fontSize: 16,
    color: 'rgba(255, 255, 255, 0.7)',
  },
  section: {
    marginHorizontal: 20,
    marginBottom: 25,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: 'white',
    marginBottom: 15,
  },
  metricsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  chartContainer: {
    backgroundColor: 'rgba(255, 255, 255, 0.05)',
    borderRadius: 16,
    padding: 10,
  },
  chart: {
    borderRadius: 16,
  },
  noDataText: {
    color: 'rgba(255, 255, 255, 0.5)',
    textAlign: 'center',
    fontStyle: 'italic',
    padding: 20,
  },
});