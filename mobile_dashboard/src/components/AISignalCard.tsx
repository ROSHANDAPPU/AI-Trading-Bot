import React from 'react';
import {View, Text, StyleSheet} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import LinearGradient from 'react-native-linear-gradient';

interface AISignal {
  symbol: string;
  signal: 'BUY' | 'SELL' | 'HOLD';
  confidence: number;
  timestamp: string;
  price: number;
}

interface AISignalCardProps {
  signal: AISignal;
}

export default function AISignalCard({signal}: AISignalCardProps) {
  const getSignalColor = () => {
    switch (signal.signal) {
      case 'BUY': return '#4CAF50';
      case 'SELL': return '#F44336';
      default: return '#FF9800';
    }
  };
  
  const getSignalIcon = () => {
    switch (signal.signal) {
      case 'BUY': return 'trending-up';
      case 'SELL': return 'trending-down';
      default: return 'trending-flat';
    }
  };
  
  return (
    <LinearGradient
      colors={['rgba(255, 255, 255, 0.08)', 'rgba(255, 255, 255, 0.03)']}
      style={styles.container}>
      <View style={styles.header}>
        <View style={styles.symbolContainer}>
          <Text style={styles.symbol}>{signal.symbol}</Text>
          <Text style={styles.price}>${signal.price.toLocaleString()}</Text>
        </View>
        <View style={[styles.signalBadge, {backgroundColor: getSignalColor()}]}>
          <Icon name={getSignalIcon()} size={16} color="white" />
          <Text style={styles.signalText}>{signal.signal}</Text>
        </View>
      </View>
      
      <View style={styles.details}>
        <View style={styles.confidenceContainer}>
          <Text style={styles.confidenceLabel}>Confidence</Text>
          <View style={styles.confidenceBar}>
            <View 
              style={[
                styles.confidenceFill,
                {width: `${signal.confidence * 100}%`, backgroundColor: getSignalColor()}
              ]}
            />
          </View>
          <Text style={styles.confidenceValue}>{(signal.confidence * 100).toFixed(0)}%</Text>
        </View>
        
        <Text style={styles.timestamp}>
          {new Date(signal.timestamp).toLocaleTimeString()}
        </Text>
      </View>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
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
    marginBottom: 12,
  },
  symbolContainer: {
    flex: 1,
  },
  symbol: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  price: {
    color: 'rgba(255, 255, 255, 0.7)',
    fontSize: 12,
  },
  signalBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  signalText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 4,
  },
  details: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  confidenceContainer: {
    flex: 1,
    marginRight: 15,
  },
  confidenceLabel: {
    color: 'rgba(255, 255, 255, 0.7)',
    fontSize: 10,
    marginBottom: 4,
  },
  confidenceBar: {
    height: 4,
    backgroundColor: 'rgba(255, 255, 255, 0.2)',
    borderRadius: 2,
    marginBottom: 2,
  },
  confidenceFill: {
    height: '100%',
    borderRadius: 2,
  },
  confidenceValue: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  timestamp: {
    color: 'rgba(255, 255, 255, 0.5)',
    fontSize: 10,
  },
});