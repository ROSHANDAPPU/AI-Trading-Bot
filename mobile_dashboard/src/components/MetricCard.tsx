import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import LinearGradient from 'react-native-linear-gradient';

interface MetricCardProps {
  title: string;
  value: string | number;
  change: number;
  icon: string;
}

export default function MetricCard({title, value, change, icon}: MetricCardProps) {
  const isPositive = change >= 0;
  
  return (
    <LinearGradient
      colors={['rgba(255, 255, 255, 0.1)', 'rgba(255, 255, 255, 0.05)']}
      style={styles.container}>
      <View style={styles.header}>
        <Icon name={icon} size={24} color="rgba(255, 255, 255, 0.8)" />
        {change !== 0 && (
          <View style={[styles.changeContainer, {backgroundColor: isPositive ? '#4CAF50' : '#F44336'}]}>
            <Text style={styles.changeText}>
              {isPositive ? '+' : ''}{change.toFixed(1)}%
            </Text>
          </View>
        )}
      </View>
      <Text style={styles.title}>{title}</Text>
      <Text style={styles.value}>{value}</Text>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    width: '48%',
    padding: 15,
    borderRadius: 12,
    marginBottom: 10,
    borderWidth: 1,
    borderColor: 'rgba(255, 255, 255, 0.1)',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  changeContainer: {
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 8,
  },
  changeText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  title: {
    color: 'rgba(255, 255, 255, 0.7)',
    fontSize: 12,
    marginBottom: 5,
  },
  value: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
  },
});